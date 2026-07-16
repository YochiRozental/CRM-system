import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.party import PartyEditRead, PartyUpdateRequest
from app.services.party_service import PartyNotFoundError, get_party_edit, update_party

router = APIRouter(prefix="/api/parties", tags=["parties"])


@router.get(
    "/{party_id}",
    response_model=PartyEditRead,
    dependencies=[Depends(require_permission("parties", "read"))],
)
def get_party_endpoint(party_id: uuid.UUID, db: Session = Depends(get_db)) -> PartyEditRead:
    try:
        return get_party_edit(db, party_id)
    except PartyNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/{party_id}", response_model=PartyEditRead)
def update_party_endpoint(
    party_id: uuid.UUID,
    payload: PartyUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("parties", "update")),
) -> PartyEditRead:
    try:
        return update_party(db, party_id, payload, current_user)
    except PartyNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
