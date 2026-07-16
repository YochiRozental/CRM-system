"""Lead/opportunity tracking, always linked to a Party (never duplicating
identity fields)."""
from __future__ import annotations

import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.mixins import CreatedByMixin, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.db.session import Base
from app.utils.enums import LeadStatus


class Campaign(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    __tablename__ = "campaigns"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    cost: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    leads: Mapped[list["Lead"]] = relationship(back_populates="campaign")


class Lead(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    """A sales opportunity/process linked to a Party. Converting a lead to
    a customer never copies this row - it only changes the Party's roles
    (see PartyRole) while this record, and all its timeline history,
    remains untouched and permanently linked."""

    __tablename__ = "leads"

    party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[LeadStatus] = mapped_column(
        String(30), nullable=False, default=LeadStatus.NEW
    )
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    campaign_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="RESTRICT"), nullable=True
    )
    classification: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    business_info: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    assigned_user_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    reminder_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    campaign: Mapped["Campaign | None"] = relationship(back_populates="leads")
