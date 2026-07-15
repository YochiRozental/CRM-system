import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.party import Organization, Party
from app.models.user import User
from app.repositories.party_repository import PartyRepository
from app.schemas.organization import OrganizationCreateRequest, OrganizationRead
from app.services.duplication_service import find_candidate_parties
from app.services.party_service import to_party_read
from app.utils.enums import ActorType, AuditAction, PartyType
from app.utils.normalization import PhoneNormalizationError, normalize_email, normalize_phone


class OrganizationServiceError(Exception):
    pass


class OrganizationNotFoundError(OrganizationServiceError):
    pass


class DuplicateOrganizationError(OrganizationServiceError):
    def __init__(self, existing_party_id: uuid.UUID):
        self.existing_party_id = existing_party_id
        super().__init__(
            f"An organization with this company_number already exists (party_id={existing_party_id})"
        )


def _normalize_or_none(raw: str | None, normalizer) -> str | None:
    if not raw:
        return None
    try:
        return normalizer(raw)
    except (PhoneNormalizationError, ValueError):
        return None


def create_organization(
    db: Session, request: OrganizationCreateRequest, current_user: User
) -> OrganizationRead:
    if request.company_number:
        candidates = find_candidate_parties(db, company_number=request.company_number)
        if candidates:
            raise DuplicateOrganizationError(candidates[0].id)

    party = Party(
        party_type=PartyType.ORGANIZATION,
        phone_raw=request.phone,
        phone_normalized=_normalize_or_none(request.phone, normalize_phone),
        email_raw=request.email,
        email_normalized=_normalize_or_none(request.email, normalize_email),
        address=request.address,
        city=request.city,
        created_by=current_user.id,
    )
    db.add(party)
    db.flush()

    org = Organization(
        party_id=party.id,
        legal_name=request.legal_name,
        trade_name=request.trade_name,
        company_number=request.company_number,
        org_type=request.org_type,
        parent_party_id=request.parent_party_id,
    )
    db.add(org)
    db.flush()

    record_event(
        db,
        entity_type="organization",
        entity_id=party.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()
    return _to_organization_read(db, org)


def list_organizations(db: Session, limit: int = 100, offset: int = 0) -> list[OrganizationRead]:
    stmt = (
        select(Organization)
        .join(Party, Party.id == Organization.party_id)
        .where(Party.archived_at.is_(None))
        .limit(limit)
        .offset(offset)
    )
    orgs = list(db.execute(stmt).scalars().all())
    return [_to_organization_read(db, o) for o in orgs]


def get_organization(db: Session, party_id: uuid.UUID) -> OrganizationRead:
    org = db.get(Organization, party_id)
    if org is None:
        raise OrganizationNotFoundError(f"Organization {party_id} not found")
    return _to_organization_read(db, org)


def _to_organization_read(db: Session, org: Organization) -> OrganizationRead:
    party = db.get(Party, org.party_id)
    return OrganizationRead(
        party_id=org.party_id,
        legal_name=org.legal_name,
        trade_name=org.trade_name,
        company_number=org.company_number,
        org_type=org.org_type,
        parent_party_id=org.parent_party_id,
        party=to_party_read(db, party),
    )
