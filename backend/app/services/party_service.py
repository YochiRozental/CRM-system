"""Party-related helpers shared by Lead/Party endpoints.

Kept separate from `duplication_service` (which only finds match
candidates) - this module is about presenting a Party consistently once
you already have one in hand.
"""
from sqlalchemy.orm import Session

from app.models.party import Party
from app.schemas.party import PartyCandidate, PartyRead
from app.utils.enums import PartyType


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
