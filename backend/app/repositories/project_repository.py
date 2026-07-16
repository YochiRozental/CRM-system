from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    def __init__(self, db: Session):
        super().__init__(db, Project)

    def list_active(
        self, *, party_id=None, status: str | None = None, limit: int = 100, offset: int = 0
    ) -> list[Project]:
        stmt = select(Project).where(Project.archived_at.is_(None))
        if party_id:
            stmt = stmt.where(Project.party_id == party_id)
        if status:
            stmt = stmt.where(Project.status == status)
        stmt = stmt.order_by(Project.created_at.desc()).limit(limit).offset(offset)
        return list(self.db.execute(stmt).scalars().all())
