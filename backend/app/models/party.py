"""Party-centric identity model.

`parties` is the single, neutral business identity for any person or
organization the office deals with. `persons` / `organizations` are 1:1
extensions depending on `party_type`. Roles (prospect/customer/supplier/...)
are tracked over time in `party_roles`, never baked into `parties` itself.
"""
from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.mixins import CreatedByMixin, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.db.session import Base
from app.utils.enums import PartyRoleStatus, PartyRoleType, PartyType


class Party(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    """The neutral business identity. Never carries a customer/role status."""

    __tablename__ = "parties"

    party_type: Mapped[PartyType] = mapped_column(
        String(20), nullable=False
    )

    # Phone/email are stored both raw (as entered) and normalized (for
    # duplicate-checking / search). Deliberately NOT unique - the same
    # phone/email can legitimately appear on more than one party record
    # (shared family phone, shared office line, data-entry realities).
    phone_raw: Mapped[str | None] = mapped_column(String(50), nullable=True)
    phone_normalized: Mapped[str | None] = mapped_column(String(20), nullable=True)
    email_raw: Mapped[str | None] = mapped_column(String(255), nullable=True)
    email_normalized: Mapped[str | None] = mapped_column(String(255), nullable=True)

    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    preferred_language: Mapped[str | None] = mapped_column(String(10), nullable=True)
    preferred_channel: Mapped[str | None] = mapped_column(String(50), nullable=True)

    person: Mapped["Person | None"] = relationship(back_populates="party", uselist=False)
    organization: Mapped["Organization | None"] = relationship(
        back_populates="party", uselist=False, foreign_keys="Organization.party_id"
    )
    roles: Mapped[list["PartyRole"]] = relationship(back_populates="party")
    customer_profile: Mapped["CustomerProfile | None"] = relationship(
        back_populates="party", uselist=False
    )


class Person(Base):
    """1:1 extension of Party for an individual human."""

    __tablename__ = "persons"

    party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), primary_key=True
    )
    first_name: Mapped[str] = mapped_column(String(150), nullable=False)
    last_name: Mapped[str] = mapped_column(String(150), nullable=False)
    national_id: Mapped[str | None] = mapped_column(String(20), nullable=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)

    party: Mapped["Party"] = relationship(back_populates="person")


class Organization(Base):
    """1:1 extension of Party for a company / authority / non-profit."""

    __tablename__ = "organizations"

    party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), primary_key=True
    )
    legal_name: Mapped[str] = mapped_column(String(255), nullable=False)
    trade_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    company_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    org_type: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Self-reference for departments/branches (e.g. a municipality's
    # engineering department is itself a Party/Organization whose parent
    # is the municipality).
    parent_party_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=True
    )

    party: Mapped["Party"] = relationship(back_populates="organization", foreign_keys=[party_id])
    parent: Mapped["Party | None"] = relationship(foreign_keys=[parent_party_id])


class PartyRole(UUIDPrimaryKeyMixin, TimestampMixin, CreatedByMixin, Base):
    """A role a Party plays over time (prospect, customer, supplier...).

    History is preserved via status + valid_from/valid_to rather than by
    mutating a single status field - a party can regain a role later
    without losing the record of the earlier period.
    """

    __tablename__ = "party_roles"

    party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=False
    )
    role_type: Mapped[PartyRoleType] = mapped_column(String(30), nullable=False)
    status: Mapped[PartyRoleStatus] = mapped_column(
        String(20), nullable=False, default=PartyRoleStatus.ACTIVE
    )
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    party: Mapped["Party"] = relationship(back_populates="roles")


class CustomerProfile(CreatedByMixin, TimestampMixin, SoftDeleteMixin, Base):
    """Customer-management-specific data only - never duplicates identity
    fields that already live on `parties`/`persons`/`organizations`."""

    __tablename__ = "customer_profiles"

    party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), primary_key=True
    )
    preferred_payment_terms: Mapped[str | None] = mapped_column(String(255), nullable=True)
    assigned_account_manager_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    party: Mapped["Party"] = relationship(back_populates="customer_profile")


class PartyRelationship(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    """A concrete relationship between two parties (e.g. Person is the
    'signatory' of an Organization, or a family relation between two
    persons). Distinct from PartyRole, which is a role a party plays on
    its own rather than in relation to a specific other party."""

    __tablename__ = "party_relationships"

    from_party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=False
    )
    to_party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(100), nullable=False)
    permissions: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    valid_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    valid_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_document: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    from_party: Mapped["Party"] = relationship(foreign_keys=[from_party_id])
    to_party: Mapped["Party"] = relationship(foreign_keys=[to_party_id])
