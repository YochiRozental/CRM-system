from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.models.timeline import TimelineEvent
from app.repositories.base import BaseRepository


class LeadRepository(BaseRepository[Lead]):
    def __init__(self, db: Session):
        super().__init__(db, Lead)

    def list_active(
        self,
        *,
        status: str | None = None,
        assigned_user_id=None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Lead]:
        stmt = select(Lead).where(Lead.archived_at.is_(None))
        if status:
            stmt = stmt.where(Lead.status == status)
        if assigned_user_id:
            stmt = stmt.where(Lead.assigned_user_id == assigned_user_id)
        stmt = stmt.order_by(Lead.created_at.desc()).limit(limit).offset(offset)
        return list(self.db.execute(stmt).scalars().all())

    def list_by_date_field_in_range(
        self, *, date_field: str, start_date, end_date, assigned_user_id=None
    ) -> list[Lead]:
        """date_field is either 'reminder_date' (a Date column) or
        'created_at' (a DateTime column) - both compared against plain
        dates since the work-board groups everything by calendar day."""
        column = Lead.reminder_date if date_field == "reminder_date" else Lead.created_at
        stmt = select(Lead).where(Lead.archived_at.is_(None))
        if date_field == "reminder_date":
            stmt = stmt.where(column.is_not(None), column >= start_date, column <= end_date)
        else:
            stmt = stmt.where(func.date(column) >= start_date, func.date(column) <= end_date)
        if assigned_user_id:
            stmt = stmt.where(Lead.assigned_user_id == assigned_user_id)
        return list(self.db.execute(stmt).scalars().all())


class TimelineEventRepository(BaseRepository[TimelineEvent]):
    def __init__(self, db: Session):
        super().__init__(db, TimelineEvent)

    def list_for_lead(self, lead_id) -> list[TimelineEvent]:
        stmt = (
            select(TimelineEvent)
            .where(TimelineEvent.lead_id == lead_id)
            .order_by(TimelineEvent.created_at.asc())
        )
        return list(self.db.execute(stmt).scalars().all())
