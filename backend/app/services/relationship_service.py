import uuid

from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.party import Party, PartyRelationship
from app.models.user import User
from app.repositories.relationship_repository import PartyRelationshipRepository
from app.schemas.relationship import PartyRelationshipCreateRequest, PartyRelationshipRead
from app.services.party_service import to_party_read
from app.utils.enums import ActorType, AuditAction


class RelationshipServiceError(Exception):
    pass


class InvalidRelationshipError(RelationshipServiceError):
    pass


def create_relationship(
    db: Session, request: PartyRelationshipCreateRequest, current_user: User
) -> PartyRelationshipRead:
    if request.from_party_id == request.to_party_id:
        raise InvalidRelationshipError("A party cannot have a relationship with itself")

    relationship = PartyRelationship(
        from_party_id=request.from_party_id,
        to_party_id=request.to_party_id,
        role=request.role,
        permissions=request.permissions,
        is_primary=request.is_primary,
        notes=request.notes,
        created_by=current_user.id,
    )
    db.add(relationship)
    db.flush()

    record_event(
        db,
        entity_type="party_relationship",
        entity_id=relationship.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()
    return to_relationship_read(db, relationship)


def list_relationships_for_party(db: Session, party_id: uuid.UUID) -> list[PartyRelationshipRead]:
    repo = PartyRelationshipRepository(db)
    return [to_relationship_read(db, r) for r in repo.list_for_party(party_id)]


def to_relationship_read(db: Session, relationship: PartyRelationship) -> PartyRelationshipRead:
    from_party = db.get(Party, relationship.from_party_id)
    to_party = db.get(Party, relationship.to_party_id)
    return PartyRelationshipRead(
        id=relationship.id,
        from_party_id=relationship.from_party_id,
        to_party_id=relationship.to_party_id,
        role=relationship.role,
        is_primary=relationship.is_primary,
        permissions=relationship.permissions,
        notes=relationship.notes,
        from_party=to_party_read(db, from_party) if from_party else None,
        to_party=to_party_read(db, to_party) if to_party else None,
    )
