import uuid
from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.party import OrganizationInput, PartyCandidate, PartyRead, PersonInput
from app.utils.enums import LeadStatus


class LeadCreateRequest(BaseModel):
    """Create a lead. Exactly one of `person`/`organization` must be given
    UNLESS `existing_party_id` is given (reusing a party found via
    duplicate-check)."""

    existing_party_id: uuid.UUID | None = None
    person: PersonInput | None = None
    organization: OrganizationInput | None = None

    phone: str | None = None
    email: str | None = None
    address: str | None = None
    city: str | None = None

    source: str | None = None
    campaign_id: uuid.UUID | None = None
    classification: dict | None = None
    business_info: dict | None = None
    assigned_user_id: uuid.UUID | None = None
    reminder_date: date | None = None

    # If True, proceed even though find_candidate_parties() found matches
    # (the user reviewed them and chose to create a new party anyway).
    force_create_new_party: bool = False


class LeadCreateResponse(BaseModel):
    lead: "LeadRead | None" = None
    duplicate_candidates: list[PartyCandidate] = Field(default_factory=list)


class LeadRead(BaseModel):
    id: uuid.UUID
    party_id: uuid.UUID
    status: LeadStatus
    source: str | None
    campaign_id: uuid.UUID | None
    classification: dict | None
    business_info: dict | None
    assigned_user_id: uuid.UUID | None
    assigned_user_name: str | None = None
    reminder_date: date | None
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None
    party: PartyRead | None = None

    model_config = {"from_attributes": True}


class LeadUpdateRequest(BaseModel):
    """Partial update for lead-owned fields (not party fields)."""

    assigned_user_id: uuid.UUID | None = None
    reminder_date: date | None = None


class LeadStatusUpdateRequest(BaseModel):
    status: LeadStatus
    reason: str | None = None


class LeadConvertRequest(BaseModel):
    """Data reviewed/confirmed by the user at the moment a lead is signed
    and converted to a customer. Any field left as None is simply not
    updated - this lets the UI show a confirmation step without forcing
    every field to be re-entered."""

    note: str | None = None

    # Party contact-detail corrections, if the user caught something
    # while reviewing the conversion.
    phone: str | None = None
    email: str | None = None
    address: str | None = None
    city: str | None = None

    # customer_profiles fields
    preferred_payment_terms: str | None = None
    assigned_account_manager_id: uuid.UUID | None = None
    customer_notes: str | None = None


class TimelineEventRead(BaseModel):
    id: uuid.UUID
    event_type: str
    description: str | None
    actor_type: str
    created_at: datetime

    model_config = {"from_attributes": True}
