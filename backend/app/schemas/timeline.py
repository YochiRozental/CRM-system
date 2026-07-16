import uuid
from datetime import datetime

from pydantic import BaseModel, model_validator

from app.utils.enums import PrimaryContextType


class NoteCreateRequest(BaseModel):
    party_id: uuid.UUID | None = None
    lead_id: uuid.UUID | None = None
    property_id: uuid.UUID | None = None
    project_id: uuid.UUID | None = None
    primary_context_type: PrimaryContextType
    text: str

    @model_validator(mode="after")
    def _check_context(self):
        if not any([self.party_id, self.lead_id, self.property_id, self.project_id]):
            raise ValueError("At least one of party_id/lead_id/property_id/project_id is required")
        return self


class TimelineEventReadFull(BaseModel):
    id: uuid.UUID
    party_id: uuid.UUID | None
    lead_id: uuid.UUID | None
    property_id: uuid.UUID | None
    project_id: uuid.UUID | None
    event_type: str
    description: str | None
    actor_type: str
    created_at: datetime

    model_config = {"from_attributes": True}
