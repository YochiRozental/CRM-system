"""Audit trail.

Deliberately has NO hard foreign key on `actor_ref`: the actor can be a
human user, an AI agent, a system automation, an external integration, or
a scheduled job - none of which necessarily share one physical table today.
`actor_type` + `actor_ref` + `actor_display_name` together identify who (or
what) performed the action without forcing a premature FK design.
"""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.mixins import UUIDPrimaryKeyMixin
from app.db.session import Base
from app.utils.enums import ActorType, AuditAction


class AuditEvent(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "audit_events"

    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    action: Mapped[AuditAction] = mapped_column(String(30), nullable=False)

    actor_type: Mapped[ActorType] = mapped_column(String(30), nullable=False)
    actor_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    actor_display_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    source_channel: Mapped[str | None] = mapped_column(String(100), nullable=True)
    correlation_id: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)

    changes_before: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    changes_after: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    extra_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
