import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.party import PartyRead
from app.schemas.property import PartyPropertyLinkRead
from app.schemas.relationship import PartyRelationshipRead
from app.utils.enums import PartyRoleStatus, PartyRoleType


class PartyRoleRead(BaseModel):
    id: uuid.UUID
    role_type: PartyRoleType
    status: PartyRoleStatus
    valid_from: datetime
    valid_to: datetime | None

    model_config = {"from_attributes": True}


class CustomerListItem(BaseModel):
    party: PartyRead
    active_roles: list[PartyRoleType]

    model_config = {"from_attributes": True}


class CustomerDetail(BaseModel):
    party: PartyRead
    roles: list[PartyRoleRead]
    relationships: list[PartyRelationshipRead]
    property_links: list[PartyPropertyLinkRead]
