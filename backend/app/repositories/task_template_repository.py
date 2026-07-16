from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.task_template import TaskTemplate
from app.repositories.base import BaseRepository


class TaskTemplateRepository(BaseRepository[TaskTemplate]):
    def __init__(self, db: Session):
        super().__init__(db, TaskTemplate)

    def get_with_items(self, template_id):
        stmt = (
            select(TaskTemplate)
            .where(TaskTemplate.id == template_id)
            .options(selectinload(TaskTemplate.items))
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_active(self):
        stmt = (
            select(TaskTemplate)
            .where(TaskTemplate.archived_at.is_(None))
            .options(selectinload(TaskTemplate.items))
            .order_by(TaskTemplate.created_at.desc())
        )
        return list(self.db.execute(stmt).scalars().all())
