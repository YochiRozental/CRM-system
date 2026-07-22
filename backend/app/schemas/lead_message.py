import uuid
from datetime import datetime

from pydantic import BaseModel


class LeadMessageCreateRequest(BaseModel):
    body: str


class LeadMessageRead(BaseModel):
    id: uuid.UUID
    lead_id: uuid.UUID
    author_user_id: uuid.UUID
    author_name: str | None
    body: str
    created_at: datetime

    model_config = {"from_attributes": True}
