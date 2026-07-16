import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.task import TaskCreateRequest, TaskRead, TaskStatusUpdateRequest
from app.services.task_service import TaskNotFoundError, create_task, list_tasks, update_task_status

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("", response_model=TaskRead)
def create_task_endpoint(
    payload: TaskCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("tasks", "create")),
) -> TaskRead:
    return create_task(db, payload, current_user)


@router.get("", response_model=list[TaskRead])
def list_tasks_endpoint(
    party_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    property_id: uuid.UUID | None = None,
    project_id: uuid.UUID | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("tasks", "read")),
) -> list[TaskRead]:
    return list_tasks(
        db,
        party_id=party_id,
        lead_id=lead_id,
        property_id=property_id,
        project_id=project_id,
        current_user=current_user,
    )


@router.patch("/{task_id}/status", response_model=TaskRead)
def update_task_status_endpoint(
    task_id: uuid.UUID,
    payload: TaskStatusUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("tasks", "update")),
) -> TaskRead:
    try:
        return update_task_status(db, task_id, payload.status, current_user)
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
