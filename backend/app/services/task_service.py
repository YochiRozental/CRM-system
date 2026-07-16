import uuid

from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.timeline import Task
from app.models.user import User
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreateRequest, TaskRead
from app.utils.enums import ActorType, AuditAction, TaskStatus


class TaskServiceError(Exception):
    pass


class TaskNotFoundError(TaskServiceError):
    pass


def create_task(db: Session, request: TaskCreateRequest, current_user: User) -> TaskRead:
    task = Task(
        party_id=request.party_id,
        lead_id=request.lead_id,
        property_id=request.property_id,
        project_id=request.project_id,
        primary_context_type=request.primary_context_type,
        title=request.title,
        due_date=request.due_date,
        priority=request.priority,
        assigned_user_id=request.assigned_user_id,
        created_by=current_user.id,
    )
    db.add(task)
    db.flush()

    record_event(
        db,
        entity_type="task",
        entity_id=task.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()
    return TaskRead.model_validate(task)


def list_tasks(
    db: Session,
    *,
    party_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    property_id: uuid.UUID | None = None,
    project_id: uuid.UUID | None = None,
    current_user: User | None = None,
) -> list[TaskRead]:
    from app.permissions.service import user_can_view_all

    assigned_user_id = None
    if current_user is not None and not user_can_view_all(db, user=current_user):
        # Employees only ever see tasks assigned to them, in any context.
        assigned_user_id = current_user.id

    repo = TaskRepository(db)
    tasks = repo.list_for_context(
        party_id=party_id,
        lead_id=lead_id,
        property_id=property_id,
        project_id=project_id,
        assigned_user_id=assigned_user_id,
    )
    return [TaskRead.model_validate(t) for t in tasks]


def update_task_status(
    db: Session, task_id: uuid.UUID, new_status: TaskStatus, current_user: User
) -> TaskRead:
    repo = TaskRepository(db)
    task = repo.get(task_id)
    if task is None:
        raise TaskNotFoundError(f"Task {task_id} not found")

    old_status = task.status
    task.status = new_status
    db.flush()

    record_event(
        db,
        entity_type="task",
        entity_id=task.id,
        action=AuditAction.UPDATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        changes_before={"status": old_status.value if hasattr(old_status, "value") else old_status},
        changes_after={"status": new_status.value if hasattr(new_status, "value") else new_status},
    )
    db.commit()
    return TaskRead.model_validate(task)
