import uuid
from datetime import date, datetime

from pydantic import BaseModel, model_validator

from app.utils.enums import PrimaryContextType, TaskPriority, TaskStatus


class TaskCreateRequest(BaseModel):
    party_id: uuid.UUID | None = None
    lead_id: uuid.UUID | None = None
    property_id: uuid.UUID | None = None
    project_id: uuid.UUID | None = None
    primary_context_type: PrimaryContextType
    title: str
    due_date: date | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    assigned_user_id: uuid.UUID | None = None

    @model_validator(mode="after")
    def _check_context(self):
        if not any([self.party_id, self.lead_id, self.property_id, self.project_id]):
            raise ValueError("At least one of party_id/lead_id/property_id/project_id is required")
        return self


class TaskStatusUpdateRequest(BaseModel):
    status: TaskStatus


class TaskRead(BaseModel):
    id: uuid.UUID
    party_id: uuid.UUID | None
    lead_id: uuid.UUID | None
    property_id: uuid.UUID | None
    project_id: uuid.UUID | None
    primary_context_type: PrimaryContextType
    title: str
    due_date: date | None
    priority: TaskPriority
    status: TaskStatus
    assigned_user_id: uuid.UUID | None
    created_at: datetime
    archived_at: datetime | None

    model_config = {"from_attributes": True}
