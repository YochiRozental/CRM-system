import uuid
from datetime import datetime

from pydantic import BaseModel


class MeetingCreateRequest(BaseModel):
    title: str
    description: str | None = None
    location: str | None = None
    start_time: datetime
    end_time: datetime | None = None

    party_id: uuid.UUID | None = None
    lead_id: uuid.UUID | None = None
    property_id: uuid.UUID | None = None
    project_id: uuid.UUID | None = None
    assigned_user_id: uuid.UUID | None = None


class MeetingUpdateRequest(BaseModel):
    title: str | None = None
    description: str | None = None
    location: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    assigned_user_id: uuid.UUID | None = None


class MeetingRead(BaseModel):
    id: uuid.UUID
    title: str
    description: str | None
    location: str | None
    start_time: datetime
    end_time: datetime | None
    party_id: uuid.UUID | None
    lead_id: uuid.UUID | None
    property_id: uuid.UUID | None
    project_id: uuid.UUID | None
    assigned_user_id: uuid.UUID | None
    assigned_user_name: str | None = None

    model_config = {"from_attributes": True}
