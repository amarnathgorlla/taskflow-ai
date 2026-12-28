import hashlib
import hmac
import logging
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.models.models import User

logger = logging.getLogger(__name__)
settings = get_settings()
bearer_scheme = HTTPBearer(auto_error=False)

_firebase_app = None


def _init_firebase():
    global _firebase_app
    if _firebase_app is not None:
        return _firebase_app
    if not settings.has_firebase:
        return None
    try:
        import firebase_admin
        from firebase_admin import credentials

        if not firebase_admin._apps:
            cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
            _firebase_app = firebase_admin.initialize_app(cred)
        else:
            _firebase_app = firebase_admin.get_app()
        return _firebase_app
    except Exception as exc:
        logger.warning("Firebase Admin initialization skipped: %s", exc)
        return None


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored_hash: Optional[str]) -> bool:
    if not stored_hash or "$" not in stored_hash:
        return False
    salt, expected_hex = stored_hash.split("$", 1)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return hmac.compare_digest(digest.hex(), expected_hex)


def create_access_token(user_id: str, email: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "email": email,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(days=7)).timestamp()),
        "iss": "taskflow-ai",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def _verify_local_jwt(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None


def _verify_firebase_token(token: str) -> Optional[dict]:
    app = _init_firebase()
    if app is None:
        return None
    try:
        from firebase_admin import auth as firebase_auth

        return firebase_auth.verify_id_token(token)
    except Exception:
        return None


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials.strip()

    # 1. Try Firebase Admin SDK verification when configured
    fb_claims = _verify_firebase_token(token)
    if fb_claims:
        fb_uid = fb_claims.get("uid")
        email = fb_claims.get("email") or f"{fb_uid}@firebase.local"
        name = fb_claims.get("name") or email.split("@")[0]

        user = db.query(User).filter(User.firebase_uid == fb_uid).first()
        if not user:
            user = db.query(User).filter(User.email == email).first()
            if user:
                user.firebase_uid = fb_uid
                db.commit()
                db.refresh(user)
            else:
                user = User(firebase_uid=fb_uid, email=email, full_name=name)
                db.add(user)
                db.commit()
                db.refresh(user)
        return user

    # 2. Try local signed JWT (used in local/demo auth mode and tests)
    claims = _verify_local_jwt(token)
    if claims and claims.get("sub"):
        user = db.query(User).filter(User.id == claims["sub"]).first()
        if user:
            return user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )
