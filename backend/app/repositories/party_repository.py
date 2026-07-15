from sqlalchemy.orm import Session

from app.models.party import Organization, Party, Person
from app.repositories.base import BaseRepository


class PartyRepository(BaseRepository[Party]):
    def __init__(self, db: Session):
        super().__init__(db, Party)


class PersonRepository(BaseRepository[Person]):
    def __init__(self, db: Session):
        super().__init__(db, Person)


class OrganizationRepository(BaseRepository[Organization]):
    def __init__(self, db: Session):
        super().__init__(db, Organization)
