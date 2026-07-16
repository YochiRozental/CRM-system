import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.property import (
    PartyPropertyLinkCreateRequest,
    PartyPropertyLinkRead,
    ProjectPropertyLinkCreateRequest,
    ProjectPropertyLinkRead,
    PropertyCreateRequest,
    PropertyRead,
    PropertyUpdateRequest,
)
from app.services.property_service import (
    DuplicateProjectPropertyLinkError,
    PropertyNotFoundError,
    create_property,
    get_projects_for_property,
    get_property,
    get_property_links,
    link_party_to_property,
    link_project_to_property,
    list_properties,
    update_property,
)

router = APIRouter(prefix="/api/properties", tags=["properties"])


@router.post("", response_model=PropertyRead)
def create_property_endpoint(
    payload: PropertyCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("properties", "create")),
) -> PropertyRead:
    return create_property(db, payload, current_user)


@router.get(
    "",
    response_model=list[PropertyRead],
    dependencies=[Depends(require_permission("properties", "read"))],
)
def list_properties_endpoint(db: Session = Depends(get_db)) -> list[PropertyRead]:
    return list_properties(db)


@router.get(
    "/{property_id}",
    response_model=PropertyRead,
    dependencies=[Depends(require_permission("properties", "read"))],
)
def get_property_endpoint(property_id: uuid.UUID, db: Session = Depends(get_db)) -> PropertyRead:
    try:
        return get_property(db, property_id)
    except PropertyNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/{property_id}", response_model=PropertyRead)
def update_property_endpoint(
    property_id: uuid.UUID,
    payload: PropertyUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("properties", "update")),
) -> PropertyRead:
    try:
        return update_property(db, property_id, payload, current_user)
    except PropertyNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get(
    "/{property_id}/links",
    response_model=list[PartyPropertyLinkRead],
    dependencies=[Depends(require_permission("properties", "read"))],
)
def get_property_links_endpoint(
    property_id: uuid.UUID, db: Session = Depends(get_db)
) -> list[PartyPropertyLinkRead]:
    return get_property_links(db, property_id)


@router.post("/links", response_model=PartyPropertyLinkRead)
def create_property_link_endpoint(
    payload: PartyPropertyLinkCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("properties", "update")),
) -> PartyPropertyLinkRead:
    return link_party_to_property(db, payload, current_user)


@router.get(
    "/{property_id}/projects",
    response_model=list[ProjectPropertyLinkRead],
    dependencies=[Depends(require_permission("properties", "read"))],
)
def get_property_projects_endpoint(
    property_id: uuid.UUID, db: Session = Depends(get_db)
) -> list[ProjectPropertyLinkRead]:
    return get_projects_for_property(db, property_id)


@router.post("/project-links", response_model=ProjectPropertyLinkRead)
def create_project_property_link_endpoint(
    payload: ProjectPropertyLinkCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("properties", "update")),
) -> ProjectPropertyLinkRead:
    try:
        return link_project_to_property(db, payload, current_user)
    except DuplicateProjectPropertyLinkError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
