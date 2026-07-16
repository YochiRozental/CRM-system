"""Party-related helpers shared by Lead/Party endpoints.

Kept separate from `duplication_service` (which only finds match
candidates) - this module is about presenting a Party consistently once
you already have one in hand.
"""
import uuid

from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.party import Party
from app.models.user import User
from app.schemas.party import PartyCandidate, PartyEditRead, PartyRead, PartyUpdateRequest
from app.utils.enums import ActorType, AuditAction, PartyType
from app.utils.normalization import PhoneNormalizationError, normalize_email, normalize_phone


class PartyServiceError(Exception):
    pass


class PartyNotFoundError(PartyServiceError):
    pass


def get_display_name(db: Session, party: Party) -> str:
    if party.party_type == PartyType.PERSON and party.person:
        return f"{party.person.first_name} {party.person.last_name}".strip()
    if party.party_type == PartyType.ORGANIZATION and party.organization:
        return party.organization.legal_name
    return "(ללא שם)"


def to_party_read(db: Session, party: Party) -> PartyRead:
    return PartyRead(
        id=party.id,
        party_type=party.party_type,
        display_name=get_display_name(db, party),
        phone_raw=party.phone_raw,
        email_raw=party.email_raw,
        city=party.city,
    )


def to_party_candidate(db: Session, party: Party) -> PartyCandidate:
    return PartyCandidate(
        party_id=party.id,
        party_type=party.party_type,
        display_name=get_display_name(db, party),
        phone=party.phone_raw,
        email=party.email_raw,
    )


def _normalize_or_none(raw: str | None, normalizer) -> str | None:
    if not raw:
        return None
    try:
        return normalizer(raw)
    except (PhoneNormalizationError, ValueError):
        return None


def get_party_edit(db: Session, party_id: uuid.UUID) -> PartyEditRead:
    party = db.get(Party, party_id)
    if party is None:
        raise PartyNotFoundError(f"Party {party_id} not found")

    return PartyEditRead(
        id=party.id,
        party_type=party.party_type,
        phone=party.phone_raw,
        email=party.email_raw,
        address=party.address,
        city=party.city,
        preferred_language=party.preferred_language,
        preferred_channel=party.preferred_channel,
        first_name=party.person.first_name if party.person else None,
        last_name=party.person.last_name if party.person else None,
        national_id=party.person.national_id if party.person else None,
        legal_name=party.organization.legal_name if party.organization else None,
        trade_name=party.organization.trade_name if party.organization else None,
        company_number=party.organization.company_number if party.organization else None,
        org_type=party.organization.org_type if party.organization else None,
    )


def update_party(
    db: Session, party_id: uuid.UUID, request: PartyUpdateRequest, current_user: User
) -> PartyEditRead:
    party = db.get(Party, party_id)
    if party is None:
        raise PartyNotFoundError(f"Party {party_id} not found")

    changes_before: dict = {}
    changes_after: dict = {}

    def _apply(field: str, new_value, target=party):
        if new_value is None:
            return
        old_value = getattr(target, field)
        if old_value == new_value:
            return
        changes_before[field] = str(old_value) if old_value is not None else None
        changes_after[field] = str(new_value)
        setattr(target, field, new_value)

    if request.phone is not None:
        _apply("phone_raw", request.phone)
        party.phone_normalized = _normalize_or_none(request.phone, normalize_phone)
    if request.email is not None:
        _apply("email_raw", request.email)
        party.email_normalized = _normalize_or_none(request.email, normalize_email)
    _apply("address", request.address)
    _apply("city", request.city)
    _apply("preferred_language", request.preferred_language)
    _apply("preferred_channel", request.preferred_channel)

    if party.party_type == PartyType.PERSON and party.person:
        _apply("first_name", request.first_name, target=party.person)
        _apply("last_name", request.last_name, target=party.person)
        _apply("national_id", request.national_id, target=party.person)

    if party.party_type == PartyType.ORGANIZATION and party.organization:
        _apply("legal_name", request.legal_name, target=party.organization)
        _apply("trade_name", request.trade_name, target=party.organization)
        _apply("company_number", request.company_number, target=party.organization)
        _apply("org_type", request.org_type, target=party.organization)

    db.flush()

    if changes_after:
        record_event(
            db,
            entity_type="party",
            entity_id=party.id,
            action=AuditAction.UPDATE,
            actor_type=ActorType.USER,
            actor_ref=str(current_user.id),
            actor_display_name=current_user.name,
            changes_before=changes_before,
            changes_after=changes_after,
        )
    db.commit()
    return get_party_edit(db, party_id)
