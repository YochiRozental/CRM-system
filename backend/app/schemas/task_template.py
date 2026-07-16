import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.utils.enums import TaskPriority


class TaskTemplateItemInput(BaseModel):
    title: str
    priority: TaskPriority = TaskPriority.MEDIUM
    relative_due_days: int | None = None


class TaskTemplateCreateRequest(BaseModel):
    name: str
    description: str | None = None
    items: list[TaskTemplateItemInput] = Field(default_factory=list)


class TaskTemplateItemRead(BaseModel):
    id: uuid.UUID
    title: str
    priority: TaskPriority
    sequence: int
    relative_due_days: int | None

    model_config = {"from_attributes": True}


class TaskTemplateRead(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    created_at: datetime
    archived_at: datetime | None
    items: list[TaskTemplateItemRead]

    model_config = {"from_attributes": True}


class ApplyTaskTemplateRequest(BaseModel):
    project_id: uuid.UUID
