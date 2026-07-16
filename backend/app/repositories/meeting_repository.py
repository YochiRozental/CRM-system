from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.meeting import Meeting
from app.repositories.base import BaseRepository


class MeetingRepository(BaseRepository[Meeting]):
    def __init__(self, db: Session):
        super().__init__(db, Meeting)

    def list_in_range(
        self,
        *,
        start: datetime,
        end: datetime,
        assigned_user_id=None,
        party_id=None,
        lead_id=None,
        property_id=None,
        project_id=None,
    ) -> list[Meeting]:
        stmt = select(Meeting).where(
            Meeting.archived_at.is_(None),
            Meeting.start_time >= start,
            Meeting.start_time <= end,
        )
        if assigned_user_id:
            stmt = stmt.where(Meeting.assigned_user_id == assigned_user_id)
        if party_id:
            stmt = stmt.where(Meeting.party_id == party_id)
        if lead_id:
            stmt = stmt.where(Meeting.lead_id == lead_id)
        if property_id:
            stmt = stmt.where(Meeting.property_id == property_id)
        if project_id:
            stmt = stmt.where(Meeting.project_id == project_id)
        stmt = stmt.order_by(Meeting.start_time.asc())
        return list(self.db.execute(stmt).scalars().all())
