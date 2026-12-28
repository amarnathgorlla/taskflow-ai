from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.session import get_db
from app.models.models import Task, User
from app.schemas.schemas import DashboardStatsResponse, TaskResponse

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStatsResponse)
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tasks = (
        db.query(Task)
        .filter(Task.user_id == current_user.id)
        .order_by(Task.created_at.desc())
        .all()
    )
    today = date.today()

    total_tasks = len(tasks)
    completed_tasks = sum(1 for t in tasks if t.status == "Completed")
    pending_tasks = sum(1 for t in tasks if t.status == "Pending")
    overdue_tasks = sum(
        1 for t in tasks if t.status == "Pending" and t.due_date is not None and t.due_date < today
    )
    due_today_tasks = sum(
        1 for t in tasks if t.status == "Pending" and t.due_date is not None and t.due_date == today
    )
    recent_tasks = [TaskResponse.model_validate(t) for t in tasks[:5]]

    return DashboardStatsResponse(
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        overdue_tasks=overdue_tasks,
        due_today_tasks=due_today_tasks,
        recent_tasks=recent_tasks,
    )
