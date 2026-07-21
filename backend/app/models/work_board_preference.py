"""Per-user work-board display preferences: which sources appear on the
calendar (tasks / meetings / lead reminders) and which date field drives
their placement (e.g. a lead can be shown by its reminder_date or its
created_at)."""
from __future__ import annotations

import uuid

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.mixins import TimestampMixin
from app.db.session import Base
from app.utils.enums import LeadDateField, TaskDateField


class WorkBoardPreference(TimestampMixin, Base):
    __tablename__ = "work_board_preferences"

    user_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )

    show_tasks: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    show_meetings: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    show_leads: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    task_date_field: Mapped[TaskDateField] = mapped_column(
        String(20), nullable=False, default=TaskDateField.DUE_DATE
    )
    lead_date_field: Mapped[LeadDateField] = mapped_column(
        String(20), nullable=False, default=LeadDateField.REMINDER_DATE
    )
