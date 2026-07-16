import uuid
from datetime import date, datetime

from pydantic import BaseModel

from app.schemas.party import PartyRead
from app.utils.enums import PropertyRelationType


class PropertyCreateRequest(BaseModel):
    name: str | None = None
    property_type: str | None = None
    address: str | None = None
    city: str | None = None
    authority: str | None = None
    gush: str | None = None
    helka: str | None = None
    sub_helka: str | None = None
    plan_number: str | None = None
    ownership_status: str | None = None
    planning_info: dict | None = None
    physical_info: dict | None = None


class PropertyRead(BaseModel):
    id: uuid.UUID
    name: str | None
    property_type: str | None
    address: str | None
    city: str | None
    authority: str | None
    gush: str | None
    helka: str | None
    sub_helka: str | None
    plan_number: str | None
    ownership_status: str | None
    created_at: datetime
    archived_at: datetime | None

    model_config = {"from_attributes": True}


class PropertyUpdateRequest(BaseModel):
    """Full edit of property fields. `created_at`/`id`/`archived_at` are
    never exposed here - archiving goes through a dedicated action."""

    name: str | None = None
    property_type: str | None = None
    address: str | None = None
    city: str | None = None
    authority: str | None = None
    gush: str | None = None
    helka: str | None = None
    sub_helka: str | None = None
    plan_number: str | None = None
    ownership_status: str | None = None
    planning_info: dict | None = None
    physical_info: dict | None = None


class PartyPropertyLinkCreateRequest(BaseModel):
    party_id: uuid.UUID
    property_id: uuid.UUID
    relation_type: PropertyRelationType
    ownership_percent: float | None = None
    start_date: date | None = None
    notes: str | None = None


class PartyPropertyLinkRead(BaseModel):
    id: uuid.UUID
    party_id: uuid.UUID
    property_id: uuid.UUID
    relation_type: PropertyRelationType
    ownership_percent: float | None
    verified: bool
    party: PartyRead | None = None

    model_config = {"from_attributes": True}


class ProjectPropertyLinkCreateRequest(BaseModel):
    project_id: uuid.UUID
    property_id: uuid.UUID
    notes: str | None = None


class ProjectPropertyLinkRead(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    property_id: uuid.UUID
    notes: str | None
    property: PropertyRead | None = None
    project_name: str | None = None

    model_config = {"from_attributes": True}
