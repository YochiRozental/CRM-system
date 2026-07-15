import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.relationship import PartyRelationshipCreateRequest, PartyRelationshipRead
from app.services.relationship_service import (
    InvalidRelationshipError,
    create_relationship,
    list_relationships_for_party,
)

router = APIRouter(prefix="/api/relationships", tags=["relationships"])


@router.post("", response_model=PartyRelationshipRead)
def create_relationship_endpoint(
    payload: PartyRelationshipCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("parties", "update")),
) -> PartyRelationshipRead:
    try:
        return create_relationship(db, payload, current_user)
    except InvalidRelationshipError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get(
    "/for-party/{party_id}",
    response_model=list[PartyRelationshipRead],
    dependencies=[Depends(require_permission("parties", "read"))],
)
def list_relationships_for_party_endpoint(
    party_id: uuid.UUID, db: Session = Depends(get_db)
) -> list[PartyRelationshipRead]:
    return list_relationships_for_party(db, party_id)
