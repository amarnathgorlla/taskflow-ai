import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import get_settings
from app.database.session import Base, SessionLocal, engine
from app.routes import ai, auth, dashboard, tasks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing TaskFlow AI database tables...")
    Base.metadata.create_all(bind=engine)
    yield
    logger.info("Shutting down TaskFlow AI...")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="TaskFlow AI - Intelligent Task Management & Productivity Platform",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(ai.router)
app.include_router(dashboard.router)


@app.get("/health", tags=["System"])
def health_check():
    db_ok = False
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db_ok = True
        db.close()
    except Exception as exc:
        logger.error("Database health check failed: %s", exc)

    return {
        "status": "healthy" if db_ok else "degraded",
        "app": settings.APP_NAME,
        "database": "connected" if db_ok else "error",
        "database_backend": "postgresql" if settings.is_postgres else "sqlite-local",
        "ai_mode": "openai" if settings.has_openai else "demo",
        "auth_mode": "firebase" if settings.has_firebase else "local-demo",
    }
