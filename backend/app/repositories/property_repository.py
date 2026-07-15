from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.property import PartyPropertyLink, Property
from app.repositories.base import BaseRepository


class PropertyRepository(BaseRepository[Property]):
    def __init__(self, db: Session):
        super().__init__(db, Property)

    def list_active(self, limit: int = 100, offset: int = 0) -> list[Property]:
        stmt = (
            select(Property)
            .where(Property.archived_at.is_(None))
            .order_by(Property.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.execute(stmt).scalars().all())


class PartyPropertyLinkRepository(BaseRepository[PartyPropertyLink]):
    def __init__(self, db: Session):
        super().__init__(db, PartyPropertyLink)

    def list_for_property(self, property_id) -> list[PartyPropertyLink]:
        stmt = select(PartyPropertyLink).where(
            PartyPropertyLink.property_id == property_id,
            PartyPropertyLink.archived_at.is_(None),
        )
        return list(self.db.execute(stmt).scalars().all())

    def list_for_party(self, party_id) -> list[PartyPropertyLink]:
        stmt = select(PartyPropertyLink).where(
            PartyPropertyLink.party_id == party_id,
            PartyPropertyLink.archived_at.is_(None),
        )
        return list(self.db.execute(stmt).scalars().all())
