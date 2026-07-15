"""Duplicate-check service.

Before creating a new Party, callers should check whether one already
exists for the same person/organization, per the business rule: "if a
possible match exists, the system does not create a new record automatically
- it shows the user the possible records."

This module only *finds candidates* - it never blocks or auto-merges.
The decision to reuse an existing party or create a new one belongs to
the caller (Service layer / eventually the UI).
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.party import Organization, Party, Person
from app.utils.normalization import PhoneNormalizationError, normalize_email, normalize_phone


def find_candidate_parties(
    db: Session,
    *,
    phone: str | None = None,
    email: str | None = None,
    national_id: str | None = None,
    company_number: str | None = None,
) -> list[Party]:
    """Returns parties that plausibly match the given identifying details.

    Matching is deliberately simple for the MVP (exact match on normalized
    phone/email, or exact national_id/company_number) - fuzzy/partial
    matching is a documented open question for a later iteration.
    """
    candidates: dict = {}

    if national_id:
        stmt = (
            select(Party)
            .join(Person, Person.party_id == Party.id)
            .where(Person.national_id == national_id)
        )
        for party in db.execute(stmt).scalars().all():
            candidates[party.id] = party

    if company_number:
        stmt = (
            select(Party)
            .join(Organization, Organization.party_id == Party.id)
            .where(Organization.company_number == company_number)
        )
        for party in db.execute(stmt).scalars().all():
            candidates[party.id] = party

    if phone:
        try:
            phone_normalized = normalize_phone(phone)
            stmt = select(Party).where(Party.phone_normalized == phone_normalized)
            for party in db.execute(stmt).scalars().all():
                candidates[party.id] = party
        except PhoneNormalizationError:
            pass

    if email:
        try:
            email_normalized = normalize_email(email)
            stmt = select(Party).where(Party.email_normalized == email_normalized)
            for party in db.execute(stmt).scalars().all():
                candidates[party.id] = party
        except ValueError:
            pass

    return list(candidates.values())
