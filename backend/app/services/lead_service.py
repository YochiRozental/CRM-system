"""Lead business logic.

Key invariant from the approved architecture: converting a lead to a
customer NEVER copies or creates a new identity record. It only adds a
`party_roles` row (role_type=customer) to the party the lead already
points at. The `leads` row, and every `timeline_events`/`tasks` row linked
to it, are untouched.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session, selectinload

from app.audit.service import record_event
from app.models.lead import Lead
from app.models.party import CustomerProfile, Organization, Party, PartyRole, Person
from app.models.timeline import TimelineEvent
from app.models.user import User
from app.repositories.lead_repository import LeadRepository, TimelineEventRepository
from app.repositories.party_repository import PartyRepository
from app.schemas.lead import (
    LeadConvertRequest,
    LeadCreateRequest,
    LeadCreateResponse,
    LeadRead,
    LeadUpdateRequest,
    TimelineEventRead,
)
from app.services.duplication_service import find_candidate_parties
from app.services.party_service import to_party_candidate, to_party_read
from app.utils.enums import (
    ActorType,
    AuditAction,
    LeadStatus,
    PartyRoleStatus,
    PartyRoleType,
    PartyType,
    PrimaryContextType,
)
from app.utils.normalization import PhoneNormalizationError, normalize_email, normalize_phone


class LeadServiceError(Exception):
    pass


class LeadNotFoundError(LeadServiceError):
    pass


class InvalidLeadRequestError(LeadServiceError):
    pass


def _normalize_or_none(raw: str | None, normalizer) -> str | None:
    if not raw:
        return None
    try:
        return normalizer(raw)
    except (PhoneNormalizationError, ValueError):
        return None


def _create_new_party(
    db: Session,
    request: LeadCreateRequest,
    current_user: User,
) -> Party:
    if request.person is None and request.organization is None:
        raise InvalidLeadRequestError(
            "Either 'person' or 'organization' must be provided when not reusing an existing party"
        )
    if request.person is not None and request.organization is not None:
        raise InvalidLeadRequestError("Provide only one of 'person' or 'organization', not both")

    party_type = PartyType.PERSON if request.person else PartyType.ORGANIZATION

    party = Party(
        party_type=party_type,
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

    if request.person:
        db.add(
            Person(
                party_id=party.id,
                first_name=request.person.first_name,
                last_name=request.person.last_name,
                national_id=request.person.national_id,
            )
        )
    else:
        db.add(
            Organization(
                party_id=party.id,
                legal_name=request.organization.legal_name,
                trade_name=request.organization.trade_name,
                company_number=request.organization.company_number,
            )
        )
    db.flush()

    record_event(
        db,
        entity_type="party",
        entity_id=party.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    return party


def create_lead(
    db: Session, request: LeadCreateRequest, current_user: User
) -> LeadCreateResponse:
    party: Party | None = None

    if request.existing_party_id is not None:
        party_repo = PartyRepository(db)
        party = party_repo.get(request.existing_party_id)
        if party is None:
            raise InvalidLeadRequestError(
                f"existing_party_id {request.existing_party_id} does not exist"
            )
    else:
        # Run duplicate-check first, using whatever identifying details
        # were supplied on the request or the nested person/organization.
        national_id = request.person.national_id if request.person else None
        company_number = request.organization.company_number if request.organization else None

        candidates = find_candidate_parties(
            db,
            phone=request.phone,
            email=request.email,
            national_id=national_id,
            company_number=company_number,
        )

        if candidates and not request.force_create_new_party:
            return LeadCreateResponse(
                lead=None,
                duplicate_candidates=[to_party_candidate(db, p) for p in candidates],
            )

        party = _create_new_party(db, request, current_user)

    lead = Lead(
        party_id=party.id,
        status=LeadStatus.NEW,
        source=request.source,
        campaign_id=request.campaign_id,
        classification=request.classification,
        business_info=request.business_info,
        assigned_user_id=request.assigned_user_id,
        reminder_date=request.reminder_date,
        created_by=current_user.id,
    )
    db.add(lead)
    db.flush()

    db.add(
        TimelineEvent(
            party_id=party.id,
            lead_id=lead.id,
            primary_context_type=PrimaryContextType.LEAD,
            event_type="lead_created",
            description=f"Lead created via {request.source or 'manual'}",
            actor_type=ActorType.USER.value,
            actor_id=current_user.id,
            source=request.source,
        )
    )
    record_event(
        db,
        entity_type="lead",
        entity_id=lead.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()

    return LeadCreateResponse(lead=_to_lead_read(db, lead), duplicate_candidates=[])


def list_leads(
    db: Session,
    *,
    status: str | None = None,
    assigned_user_id: uuid.UUID | None = None,
    current_user: User | None = None,
) -> list[LeadRead]:
    from app.permissions.service import user_can_view_all

    if current_user is not None and not user_can_view_all(db, user=current_user):
        # Employees only ever see their own leads, regardless of what
        # assigned_user_id filter (if any) was requested.
        assigned_user_id = current_user.id

    repo = LeadRepository(db)
    leads = repo.list_active(status=status, assigned_user_id=assigned_user_id)
    return [_to_lead_read(db, lead) for lead in leads]


def get_lead(db: Session, lead_id: uuid.UUID) -> LeadRead:
    repo = LeadRepository(db)
    lead = repo.get(lead_id)
    if lead is None:
        raise LeadNotFoundError(f"Lead {lead_id} not found")
    return _to_lead_read(db, lead)


def get_lead_timeline(db: Session, lead_id: uuid.UUID) -> list[TimelineEventRead]:
    repo = TimelineEventRepository(db)
    events = repo.list_for_lead(lead_id)
    return [TimelineEventRead.model_validate(e) for e in events]


def update_lead_status(
    db: Session,
    lead_id: uuid.UUID,
    new_status: LeadStatus,
    current_user: User,
    reason: str | None = None,
) -> LeadRead:
    repo = LeadRepository(db)
    lead = repo.get(lead_id)
    if lead is None:
        raise LeadNotFoundError(f"Lead {lead_id} not found")

    old_status = lead.status
    lead.status = new_status
    db.flush()

    db.add(
        TimelineEvent(
            party_id=lead.party_id,
            lead_id=lead.id,
            primary_context_type=PrimaryContextType.LEAD,
            event_type="status_change",
            description=f"{old_status} -> {new_status}" + (f" ({reason})" if reason else ""),
            actor_type=ActorType.USER.value,
            actor_id=current_user.id,
        )
    )
    record_event(
        db,
        entity_type="lead",
        entity_id=lead.id,
        action=AuditAction.UPDATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        changes_before={"status": old_status.value if hasattr(old_status, "value") else old_status},
        changes_after={"status": new_status.value if hasattr(new_status, "value") else new_status},
    )
    db.commit()
    return _to_lead_read(db, lead)


def update_lead_details(
    db: Session, lead_id: uuid.UUID, request: LeadUpdateRequest, current_user: User
) -> LeadRead:
    repo = LeadRepository(db)
    lead = repo.get(lead_id)
    if lead is None:
        raise LeadNotFoundError(f"Lead {lead_id} not found")

    changes_before: dict = {}
    changes_after: dict = {}

    if request.assigned_user_id is not None and request.assigned_user_id != lead.assigned_user_id:
        changes_before["assigned_user_id"] = str(lead.assigned_user_id) if lead.assigned_user_id else None
        lead.assigned_user_id = request.assigned_user_id
        changes_after["assigned_user_id"] = str(request.assigned_user_id)

    if request.reminder_date is not None and request.reminder_date != lead.reminder_date:
        changes_before["reminder_date"] = str(lead.reminder_date) if lead.reminder_date else None
        lead.reminder_date = request.reminder_date
        changes_after["reminder_date"] = str(request.reminder_date)

    db.flush()

    if changes_after:
        record_event(
            db,
            entity_type="lead",
            entity_id=lead.id,
            action=AuditAction.UPDATE,
            actor_type=ActorType.USER,
            actor_ref=str(current_user.id),
            actor_display_name=current_user.name,
            changes_before=changes_before,
            changes_after=changes_after,
        )
    db.commit()
    return _to_lead_read(db, lead)


def convert_lead_to_customer(
    db: Session, lead_id: uuid.UUID, current_user: User, request: LeadConvertRequest | None = None
) -> LeadRead:
    """Adds a `customer` party_role to the lead's party. Never copies or
    duplicates the lead/party rows themselves.

    `request` carries the data the user confirmed/corrected at the moment
    of conversion: party contact-detail corrections and customer_profile
    fields (account manager, payment terms). Any field left unset is
    simply not touched."""
    if request is None:
        request = LeadConvertRequest()

    repo = LeadRepository(db)
    lead = repo.get(lead_id)
    if lead is None:
        raise LeadNotFoundError(f"Lead {lead_id} not found")

    party = db.get(Party, lead.party_id)

    already_customer = any(
        role.role_type == PartyRoleType.CUSTOMER and role.valid_to is None for role in party.roles
    )
    if not already_customer:
        db.add(
            PartyRole(
                party_id=lead.party_id,
                role_type=PartyRoleType.CUSTOMER,
                status=PartyRoleStatus.ACTIVE,
                valid_from=datetime.now(timezone.utc),
                created_by=current_user.id,
            )
        )
        db.flush()

    # Apply any party contact-detail corrections the user made during review.
    party_changed = False
    if request.phone is not None:
        party.phone_raw = request.phone
        party.phone_normalized = _normalize_or_none(request.phone, normalize_phone)
        party_changed = True
    if request.email is not None:
        party.email_raw = request.email
        party.email_normalized = _normalize_or_none(request.email, normalize_email)
        party_changed = True
    if request.address is not None:
        party.address = request.address
        party_changed = True
    if request.city is not None:
        party.city = request.city
        party_changed = True

    # Upsert customer_profiles if any customer-management fields were given.
    if request.preferred_payment_terms is not None or request.assigned_account_manager_id is not None or request.customer_notes is not None:
        profile = db.get(CustomerProfile, lead.party_id)
        if profile is None:
            profile = CustomerProfile(party_id=lead.party_id, created_by=current_user.id)
            db.add(profile)
        if request.preferred_payment_terms is not None:
            profile.preferred_payment_terms = request.preferred_payment_terms
        if request.assigned_account_manager_id is not None:
            profile.assigned_account_manager_id = request.assigned_account_manager_id
        if request.customer_notes is not None:
            profile.notes = request.customer_notes

    lead.status = LeadStatus.SIGNED
    db.flush()

    db.add(
        TimelineEvent(
            party_id=lead.party_id,
            lead_id=lead.id,
            primary_context_type=PrimaryContextType.LEAD,
            event_type="converted_to_customer",
            description=request.note or "Lead converted to customer",
            actor_type=ActorType.USER.value,
            actor_id=current_user.id,
        )
    )
    record_event(
        db,
        entity_type="party",
        entity_id=lead.party_id,
        action=AuditAction.UPDATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        extra_data={
            "reason": "lead_converted_to_customer",
            "lead_id": str(lead.id),
            "party_details_updated": party_changed,
        },
    )
    db.commit()
    return _to_lead_read(db, lead)


def _to_lead_read(db: Session, lead: Lead) -> LeadRead:
    party = db.get(Party, lead.party_id)
    assigned_user = db.get(User, lead.assigned_user_id) if lead.assigned_user_id else None
    return LeadRead(
        id=lead.id,
        party_id=lead.party_id,
        status=lead.status,
        source=lead.source,
        campaign_id=lead.campaign_id,
        classification=lead.classification,
        business_info=lead.business_info,
        assigned_user_id=lead.assigned_user_id,
        assigned_user_name=assigned_user.name if assigned_user else None,
        reminder_date=lead.reminder_date,
        created_at=lead.created_at,
        updated_at=lead.updated_at,
        archived_at=lead.archived_at,
        party=to_party_read(db, party) if party else None,
    )
