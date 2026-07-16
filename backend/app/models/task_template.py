"""Task templates: a reusable checklist of tasks that a project can
'apply' to itself, generating real Task rows in one action instead of
creating each task by hand."""
from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.mixins import CreatedByMixin, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.db.session import Base
from app.utils.enums import TaskPriority


class TaskTemplate(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    __tablename__ = "task_templates"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    items: Mapped[list["TaskTemplateItem"]] = relationship(
        back_populates="template",
        order_by="TaskTemplateItem.sequence",
        cascade="all, delete-orphan",
    )


class TaskTemplateItem(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "task_template_items"

    template_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("task_templates.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    priority: Mapped[TaskPriority] = mapped_column(
        String(20), nullable=False, default=TaskPriority.MEDIUM
    )
    sequence: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    relative_due_days: Mapped[int | None] = mapped_column(Integer, nullable=True)

    template: Mapped["TaskTemplate"] = relationship(back_populates="items")
