from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.party import PartyRole
from app.repositories.base import BaseRepository


class PartyRoleRepository(BaseRepository[PartyRole]):
    def __init__(self, db: Session):
        super().__init__(db, PartyRole)

    def list_active_by_type(self, role_type, limit: int = 100, offset: int = 0) -> list[PartyRole]:
        stmt = (
            select(PartyRole)
            .where(PartyRole.role_type == role_type, PartyRole.valid_to.is_(None))
            .order_by(PartyRole.valid_from.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.execute(stmt).scalars().all())

    def list_for_party(self, party_id) -> list[PartyRole]:
        stmt = select(PartyRole).where(PartyRole.party_id == party_id)
        return list(self.db.execute(stmt).scalars().all())
