"""Generic repository base class.

Repositories are the ONLY layer allowed to talk to the ORM/DB directly.
They must not contain business logic - that belongs in the Service layer.
"""
import uuid
from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, db: Session, model: type[ModelType]):
        self.db = db
        self.model = model

    def get(self, id_: uuid.UUID) -> ModelType | None:
        return self.db.get(self.model, id_)

    def list(self, limit: int = 100, offset: int = 0) -> list[ModelType]:
        stmt = select(self.model).limit(limit).offset(offset)
        return list(self.db.execute(stmt).scalars().all())

    def add(self, instance: ModelType) -> ModelType:
        self.db.add(instance)
        self.db.flush()
        return instance

    def delete_hard(self, instance: ModelType) -> None:
        """Physical delete. Business rows should almost never use this -
        prefer soft-archiving via the Service layer instead."""
        self.db.delete(instance)
        self.db.flush()
