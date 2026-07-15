import uuid

from sqlalchemy.orm import Session

from app.models.party import Party
from app.repositories.party_role_repository import PartyRoleRepository
from app.repositories.property_repository import PartyPropertyLinkRepository
from app.repositories.relationship_repository import PartyRelationshipRepository
from app.schemas.customer import CustomerDetail, CustomerListItem, PartyRoleRead
from app.schemas.property import PartyPropertyLinkRead
from app.schemas.relationship import PartyRelationshipRead
from app.services.party_service import to_party_read
from app.services.relationship_service import to_relationship_read
from app.utils.enums import PartyRoleType


class CustomerServiceError(Exception):
    pass


class CustomerNotFoundError(CustomerServiceError):
    pass


def list_customers(db: Session, limit: int = 100, offset: int = 0) -> list[CustomerListItem]:
    role_repo = PartyRoleRepository(db)
    active_roles = role_repo.list_active_by_type(PartyRoleType.CUSTOMER, limit=limit, offset=offset)

    result = []
    for role in active_roles:
        party = db.get(Party, role.party_id)
        if party is None or party.archived_at is not None:
            continue
        all_roles = role_repo.list_for_party(party.id)
        active_role_types = [r.role_type for r in all_roles if r.valid_to is None]
        result.append(CustomerListItem(party=to_party_read(db, party), active_roles=active_role_types))
    return result


def get_customer_detail(db: Session, party_id: uuid.UUID) -> CustomerDetail:
    party = db.get(Party, party_id)
    if party is None:
        raise CustomerNotFoundError(f"Party {party_id} not found")

    role_repo = PartyRoleRepository(db)
    roles = [PartyRoleRead.model_validate(r) for r in role_repo.list_for_party(party_id)]

    relationship_repo = PartyRelationshipRepository(db)
    relationships = [to_relationship_read(db, r) for r in relationship_repo.list_for_party(party_id)]

    link_repo = PartyPropertyLinkRepository(db)
    property_links = []
    for link in link_repo.list_for_party(party_id):
        property_links.append(
            PartyPropertyLinkRead(
                id=link.id,
                party_id=link.party_id,
                property_id=link.property_id,
                relation_type=link.relation_type,
                ownership_percent=float(link.ownership_percent) if link.ownership_percent else None,
                verified=link.verified,
                party=None,
            )
        )

    return CustomerDetail(
        party=to_party_read(db, party),
        roles=roles,
        relationships=relationships,
        property_links=property_links,
    )
