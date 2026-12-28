from datetime import date, datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


PriorityType = Literal["Low", "Medium", "High"]
StatusType = Literal["Pending", "Completed"]


# --- Auth Schemas ---
class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=255)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    firebase_uid: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    auth_mode: str
    user: UserResponse


# --- Task Schemas ---
class TaskCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(default="", max_length=5000)
    priority: PriorityType = "Medium"
    status: StatusType = "Pending"
    due_date: Optional[date] = None


class TaskUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=5000)
    priority: Optional[PriorityType] = None
    status: Optional[StatusType] = None
    due_date: Optional[date] = None


class TaskResponse(BaseModel):
    id: str
    user_id: str
    title: str
    description: str
    priority: PriorityType
    status: StatusType
    due_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Dashboard Schemas ---
class DashboardStatsResponse(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    overdue_tasks: int
    due_today_tasks: int
    recent_tasks: List[TaskResponse]


# --- AI Schemas ---
class AIBreakdownRequest(BaseModel):
    goal: str = Field(..., min_length=3, max_length=1000)
    context: str = Field(default="", max_length=2000)


class AISubtaskSuggestion(BaseModel):
    title: str
    description: str
    priority: PriorityType


class AIBreakdownResponse(BaseModel):
    goal: str
    mode: str
    completion_plan: str
    subtasks: List[AISubtaskSuggestion]


class AISummarizeRequest(BaseModel):
    include_completed: bool = False


class AISummarizeResponse(BaseModel):
    mode: str
    total_analyzed: int
    summary: str
    priority_recommendations: List[str]
