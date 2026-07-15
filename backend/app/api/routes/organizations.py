import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.organization import OrganizationCreateRequest, OrganizationRead
from app.services.organization_service import (
    DuplicateOrganizationError,
    OrganizationNotFoundError,
    create_organization,
    get_organization,
    list_organizations,
)

router = APIRouter(prefix="/api/organizations", tags=["organizations"])


@router.post("", response_model=OrganizationRead)
def create_organization_endpoint(
    payload: OrganizationCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("organizations", "create")),
) -> OrganizationRead:
    try:
        return create_organization(db, payload, current_user)
    except DuplicateOrganizationError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.get(
    "",
    response_model=list[OrganizationRead],
    dependencies=[Depends(require_permission("organizations", "read"))],
)
def list_organizations_endpoint(db: Session = Depends(get_db)) -> list[OrganizationRead]:
    return list_organizations(db)


@router.get(
    "/{party_id}",
    response_model=OrganizationRead,
    dependencies=[Depends(require_permission("organizations", "read"))],
)
def get_organization_endpoint(party_id: uuid.UUID, db: Session = Depends(get_db)) -> OrganizationRead:
    try:
        return get_organization(db, party_id)
    except OrganizationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
