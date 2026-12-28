from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.session import get_db
from app.models.models import Task, User
from app.schemas.schemas import (
    AIBreakdownRequest,
    AIBreakdownResponse,
    AISummarizeRequest,
    AISummarizeResponse,
)
from app.services.ai_service import generate_task_breakdown, summarize_tasks

router = APIRouter(prefix="/api/ai", tags=["AI Assistant"])


@router.post("/breakdown", response_model=AIBreakdownResponse)
def ai_breakdown(
    payload: AIBreakdownRequest,
    current_user: User = Depends(get_current_user),
):
    return generate_task_breakdown(payload.goal, payload.context)


@router.post("/summarize", response_model=AISummarizeResponse)
def ai_summarize(
    payload: AISummarizeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Task).filter(Task.user_id == current_user.id)
    if not payload.include_completed:
        query = query.filter(Task.status == "Pending")
    tasks = query.order_by(Task.created_at.desc()).all()
    return summarize_tasks(tasks)
