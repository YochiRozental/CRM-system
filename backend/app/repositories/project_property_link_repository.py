from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.property import ProjectPropertyLink
from app.repositories.base import BaseRepository


class ProjectPropertyLinkRepository(BaseRepository[ProjectPropertyLink]):
    def __init__(self, db: Session):
        super().__init__(db, ProjectPropertyLink)

    def list_for_project(self, project_id) -> list[ProjectPropertyLink]:
        stmt = select(ProjectPropertyLink).where(
            ProjectPropertyLink.project_id == project_id,
            ProjectPropertyLink.archived_at.is_(None),
        )
        return list(self.db.execute(stmt).scalars().all())

    def list_for_property(self, property_id) -> list[ProjectPropertyLink]:
        stmt = select(ProjectPropertyLink).where(
            ProjectPropertyLink.property_id == property_id,
            ProjectPropertyLink.archived_at.is_(None),
        )
        return list(self.db.execute(stmt).scalars().all())
