import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.task import TaskRead
from app.schemas.task_template import (
    ApplyTaskTemplateRequest,
    TaskTemplateCreateRequest,
    TaskTemplateRead,
)
from app.services.task_template_service import (
    ProjectNotFoundForTemplateError,
    TaskTemplateNotFoundError,
    apply_template_to_project,
    create_template,
    get_template,
    list_templates,
)

router = APIRouter(prefix="/api/task-templates", tags=["task-templates"])


@router.post("", response_model=TaskTemplateRead)
def create_template_endpoint(
    payload: TaskTemplateCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("tasks", "create")),
) -> TaskTemplateRead:
    return create_template(db, payload, current_user)


@router.get(
    "",
    response_model=list[TaskTemplateRead],
    dependencies=[Depends(require_permission("tasks", "read"))],
)
def list_templates_endpoint(db: Session = Depends(get_db)) -> list[TaskTemplateRead]:
    return list_templates(db)


@router.get(
    "/{template_id}",
    response_model=TaskTemplateRead,
    dependencies=[Depends(require_permission("tasks", "read"))],
)
def get_template_endpoint(template_id: uuid.UUID, db: Session = Depends(get_db)) -> TaskTemplateRead:
    try:
        return get_template(db, template_id)
    except TaskTemplateNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/{template_id}/apply", response_model=list[TaskRead])
def apply_template_endpoint(
    template_id: uuid.UUID,
    payload: ApplyTaskTemplateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("tasks", "create")),
) -> list[TaskRead]:
    try:
        return apply_template_to_project(db, template_id, payload.project_id, current_user)
    except (TaskTemplateNotFoundError, ProjectNotFoundForTemplateError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
