import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.party import PartyRead


class PartyRelationshipCreateRequest(BaseModel):
    from_party_id: uuid.UUID
    to_party_id: uuid.UUID
    role: str
    permissions: dict | None = None
    is_primary: bool = False
    notes: str | None = None


class PartyRelationshipRead(BaseModel):
    id: uuid.UUID
    from_party_id: uuid.UUID
    to_party_id: uuid.UUID
    role: str
    is_primary: bool
    permissions: dict | None
    notes: str | None
    from_party: PartyRead | None = None
    to_party: PartyRead | None = None

    model_config = {"from_attributes": True}
