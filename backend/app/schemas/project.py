import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.party import PartyRead
from app.utils.enums import ProjectStatus


class ProjectCreateRequest(BaseModel):
    party_id: uuid.UUID
    lead_id: uuid.UUID | None = None
    name: str
    description: str | None = None


class ProjectStatusUpdateRequest(BaseModel):
    status: ProjectStatus
    reason: str | None = None


class ProjectUpdateRequest(BaseModel):
    """Edit name/description. Status changes go through the dedicated
    /status endpoint; party_id/lead_id/created_at are immutable."""

    name: str | None = None
    description: str | None = None


class ProjectRead(BaseModel):
    id: uuid.UUID
    party_id: uuid.UUID
    lead_id: uuid.UUID | None
    name: str
    description: str | None
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None
    party: PartyRead | None = None

    model_config = {"from_attributes": True}
