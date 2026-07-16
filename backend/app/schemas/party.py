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


class PartyEditRead(BaseModel):
    """Flat combination of party + person/organization fields, used to
    pre-fill an edit form. Not used for lightweight list views (use
    PartyRead there)."""

    id: uuid.UUID
    party_type: PartyType
    phone: str | None
    email: str | None
    address: str | None
    city: str | None
    preferred_language: str | None
    preferred_channel: str | None

    first_name: str | None = None
    last_name: str | None = None
    national_id: str | None = None

    legal_name: str | None = None
    trade_name: str | None = None
    company_number: str | None = None
    org_type: str | None = None


class PartyUpdateRequest(BaseModel):
    """Full edit of party-owned + extension-table fields. Immutable
    fields (id, party_type, created_at, archived_at) are never exposed
    here - archiving/type changes go through dedicated actions."""

    phone: str | None = None
    email: str | None = None
    address: str | None = None
    city: str | None = None
    preferred_language: str | None = None
    preferred_channel: str | None = None

    # Person-only fields (ignored if the party is an organization)
    first_name: str | None = None
    last_name: str | None = None
    national_id: str | None = None

    # Organization-only fields (ignored if the party is a person)
    legal_name: str | None = None
    trade_name: str | None = None
    company_number: str | None = None
    org_type: str | None = None
