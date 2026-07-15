import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.party import PartyRead


class OrganizationCreateRequest(BaseModel):
    legal_name: str
    trade_name: str | None = None
    company_number: str | None = None
    org_type: str | None = None
    parent_party_id: uuid.UUID | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None
    city: str | None = None


class OrganizationRead(BaseModel):
    party_id: uuid.UUID
    legal_name: str
    trade_name: str | None
    company_number: str | None
    org_type: str | None
    parent_party_id: uuid.UUID | None
    party: PartyRead

    model_config = {"from_attributes": True}
