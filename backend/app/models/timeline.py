"""Timeline events and tasks.

Both can be linked to any combination of party / lead / property (and, from
MOD-003 onward, project) simultaneously. Two invariants are enforced at the
database level via CHECK constraints:

  1. At least one business context FK must be set.
  2. `primary_context_type` (used for display/navigation only) must point
     at a context whose corresponding FK is actually populated.

`project_id` is intentionally NOT added yet - it will be introduced when
MOD-003 (Projects) is built, together with a migration that extends both
constraints below.
"""
from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.mixins import CreatedByMixin, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.db.session import Base
from app.utils.enums import PrimaryContextType, TaskPriority, TaskStatus

_AT_LEAST_ONE_CONTEXT = (
    "party_id IS NOT NULL OR lead_id IS NOT NULL OR property_id IS NOT NULL "
    "OR project_id IS NOT NULL"
)

_PRIMARY_CONTEXT_MATCHES_FK = (
    "(primary_context_type = 'party' AND party_id IS NOT NULL) OR "
    "(primary_context_type = 'lead' AND lead_id IS NOT NULL) OR "
    "(primary_context_type = 'property' AND property_id IS NOT NULL) OR "
    "(primary_context_type = 'project' AND project_id IS NOT NULL)"
)


class TimelineEvent(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "timeline_events"
    __table_args__ = (
        CheckConstraint(_AT_LEAST_ONE_CONTEXT, name="ck_timeline_events_at_least_one_context"),
        CheckConstraint(
            _PRIMARY_CONTEXT_MATCHES_FK, name="ck_timeline_events_primary_context_matches_fk"
        ),
    )

    party_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=True
    )
    lead_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("leads.id", ondelete="RESTRICT"), nullable=True
    )
    property_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("properties.id", ondelete="RESTRICT"), nullable=True
    )
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="RESTRICT"), nullable=True
    )
    primary_context_type: Mapped[PrimaryContextType] = mapped_column(String(20), nullable=False)

    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    actor_type: Mapped[str] = mapped_column(String(30), nullable=False)
    actor_id: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source_channel: Mapped[str | None] = mapped_column(String(100), nullable=True)
    correlation_id: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)

    linked_object_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    linked_object_id: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Task(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint(_AT_LEAST_ONE_CONTEXT, name="ck_tasks_at_least_one_context"),
        CheckConstraint(_PRIMARY_CONTEXT_MATCHES_FK, name="ck_tasks_primary_context_matches_fk"),
    )

    party_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=True
    )
    lead_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("leads.id", ondelete="RESTRICT"), nullable=True
    )
    property_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("properties.id", ondelete="RESTRICT"), nullable=True
    )
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="RESTRICT"), nullable=True
    )
    primary_context_type: Mapped[PrimaryContextType] = mapped_column(String(20), nullable=False)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    assigned_user_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    priority: Mapped[TaskPriority] = mapped_column(
        String(20), nullable=False, default=TaskPriority.MEDIUM
    )
    status: Mapped[TaskStatus] = mapped_column(
        String(20), nullable=False, default=TaskStatus.OPEN
    )
    estimated_minutes: Mapped[int | None] = mapped_column(nullable=True)
