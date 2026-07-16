import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.project import ProjectCreateRequest, ProjectRead, ProjectStatusUpdateRequest, ProjectUpdateRequest
from app.schemas.property import ProjectPropertyLinkRead
from app.services.project_service import (
    ProjectNotFoundError,
    create_project,
    get_project,
    list_projects,
    update_project,
    update_project_status,
)
from app.services.property_service import get_properties_for_project

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("", response_model=ProjectRead)
def create_project_endpoint(
    payload: ProjectCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("projects", "create")),
) -> ProjectRead:
    return create_project(db, payload, current_user)


@router.get(
    "",
    response_model=list[ProjectRead],
    dependencies=[Depends(require_permission("projects", "read"))],
)
def list_projects_endpoint(
    party_id: uuid.UUID | None = None, db: Session = Depends(get_db)
) -> list[ProjectRead]:
    return list_projects(db, party_id=party_id)


@router.get(
    "/{project_id}",
    response_model=ProjectRead,
    dependencies=[Depends(require_permission("projects", "read"))],
)
def get_project_endpoint(project_id: uuid.UUID, db: Session = Depends(get_db)) -> ProjectRead:
    try:
        return get_project(db, project_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project_endpoint(
    project_id: uuid.UUID,
    payload: ProjectUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("projects", "update")),
) -> ProjectRead:
    try:
        return update_project(db, project_id, payload, current_user)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/{project_id}/status", response_model=ProjectRead)
def update_project_status_endpoint(
    project_id: uuid.UUID,
    payload: ProjectStatusUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("projects", "update")),
) -> ProjectRead:
    try:
        return update_project_status(db, project_id, payload.status, current_user, reason=payload.reason)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get(
    "/{project_id}/properties",
    response_model=list[ProjectPropertyLinkRead],
    dependencies=[Depends(require_permission("projects", "read"))],
)
def get_project_properties_endpoint(
    project_id: uuid.UUID, db: Session = Depends(get_db)
) -> list[ProjectPropertyLinkRead]:
    return get_properties_for_project(db, project_id)
