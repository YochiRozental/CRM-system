"""Project model (MOD-003 basics).

A Project always belongs to a Party (the customer/organization it's being
done for). It may optionally reference the Lead it originated from, purely
for traceability - the Lead's own history and timeline remain untouched
either way, per the same non-copying principle used for lead conversion.
"""
from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.mixins import CreatedByMixin, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.db.session import Base
from app.utils.enums import ProjectStatus


class Project(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    __tablename__ = "projects"

    party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=False
    )
    lead_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("leads.id", ondelete="RESTRICT"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[ProjectStatus] = mapped_column(
        String(20), nullable=False, default=ProjectStatus.PLANNING
    )
