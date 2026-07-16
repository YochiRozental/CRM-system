from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.timeline import Task
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    def __init__(self, db: Session):
        super().__init__(db, Task)

    def list_for_context(
        self,
        *,
        party_id=None,
        lead_id=None,
        property_id=None,
        project_id=None,
        assigned_user_id=None,
    ) -> list[Task]:
        stmt = select(Task).where(Task.archived_at.is_(None))
        if party_id:
            stmt = stmt.where(Task.party_id == party_id)
        if lead_id:
            stmt = stmt.where(Task.lead_id == lead_id)
        if property_id:
            stmt = stmt.where(Task.property_id == property_id)
        if project_id:
            stmt = stmt.where(Task.project_id == project_id)
        if assigned_user_id:
            stmt = stmt.where(Task.assigned_user_id == assigned_user_id)
        stmt = stmt.order_by(Task.created_at.desc())
        return list(self.db.execute(stmt).scalars().all())

    def list_with_due_date_in_range(self, *, start_date, end_date, assigned_user_id=None) -> list[Task]:
        stmt = select(Task).where(
            Task.archived_at.is_(None),
            Task.due_date.is_not(None),
            Task.due_date >= start_date,
            Task.due_date <= end_date,
        )
        if assigned_user_id:
            stmt = stmt.where(Task.assigned_user_id == assigned_user_id)
        stmt = stmt.order_by(Task.due_date.asc())
        return list(self.db.execute(stmt).scalars().all())
