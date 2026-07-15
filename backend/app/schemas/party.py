import uuid
from datetime import datetime

from pydantic import BaseModel

from app.utils.enums import PartyType


class PartyCandidate(BaseModel):
    """A possibly-matching existing party, returned by duplicate-check."""

    party_id: uuid.UUID
    party_type: PartyType
    display_name: str
    phone: str | None = None
    email: str | None = None


class PersonInput(BaseModel):
    first_name: str
    last_name: str
    national_id: str | None = None


class OrganizationInput(BaseModel):
    legal_name: str
    trade_name: str | None = None
    company_number: str | None = None


class PartyRead(BaseModel):
    id: uuid.UUID
    party_type: PartyType
    display_name: str
    phone_raw: str | None
    email_raw: str | None
    city: str | None

    model_config = {"from_attributes": True}
