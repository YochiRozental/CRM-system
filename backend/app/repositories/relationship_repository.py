from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.party import PartyRelationship
from app.repositories.base import BaseRepository


class PartyRelationshipRepository(BaseRepository[PartyRelationship]):
    def __init__(self, db: Session):
        super().__init__(db, PartyRelationship)

    def list_for_party(self, party_id) -> list[PartyRelationship]:
        stmt = select(PartyRelationship).where(
            or_(
                PartyRelationship.from_party_id == party_id,
                PartyRelationship.to_party_id == party_id,
            ),
            PartyRelationship.archived_at.is_(None),
        )
        return list(self.db.execute(stmt).scalars().all())
