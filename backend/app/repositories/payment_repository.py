import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.repositories.base import BaseRepository


class PaymentRepository(BaseRepository[Payment]):
    def __init__(self, db: Session):
        super().__init__(db, Payment)

    def list_active(self, *, project_id: uuid.UUID | None = None) -> list[Payment]:
        stmt = select(Payment).where(Payment.archived_at.is_(None))
        if project_id:
            stmt = stmt.where(Payment.project_id == project_id)
        stmt = stmt.order_by(Payment.due_date)
        return list(self.db.execute(stmt).scalars().all())
