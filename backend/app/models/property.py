"""Property (real-estate asset / plot) and its links to parties."""
from __future__ import annotations

import uuid
from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.mixins import CreatedByMixin, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.db.session import Base
from app.utils.enums import PropertyRelationType


class Property(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    __tablename__ = "properties"

    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    property_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    authority: Mapped[str | None] = mapped_column(String(150), nullable=True)

    gush: Mapped[str | None] = mapped_column(String(20), nullable=True)
    helka: Mapped[str | None] = mapped_column(String(20), nullable=True)
    sub_helka: Mapped[str | None] = mapped_column(String(20), nullable=True)
    plan_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ownership_status: Mapped[str | None] = mapped_column(String(100), nullable=True)

    planning_info: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    physical_info: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    external_links: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    party_links: Mapped[list["PartyPropertyLink"]] = relationship(back_populates="property")


class PartyPropertyLink(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    __tablename__ = "party_property_links"

    party_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="RESTRICT"), nullable=False
    )
    property_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("properties.id", ondelete="RESTRICT"), nullable=False
    )
    relation_type: Mapped[PropertyRelationType] = mapped_column(String(30), nullable=False)
    ownership_percent: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_document: Mapped[str | None] = mapped_column(String(255), nullable=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    property: Mapped["Property"] = relationship(back_populates="party_links")


class ProjectPropertyLink(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, CreatedByMixin, Base):
    """Many-to-many link between Project and Property - a project can
    touch several properties (e.g. a subdivision), and a property can be
    the subject of several projects over time (e.g. distinct renovation
    phases)."""

    __tablename__ = "project_property_links"

    project_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="RESTRICT"), nullable=False
    )
    property_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("properties.id", ondelete="RESTRICT"), nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    property: Mapped["Property"] = relationship()
