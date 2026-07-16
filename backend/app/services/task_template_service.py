import uuid
from datetime import timedelta

from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.project import Project
from app.models.task_template import TaskTemplate, TaskTemplateItem
from app.models.timeline import Task
from app.models.user import User
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_template_repository import TaskTemplateRepository
from app.schemas.task import TaskRead
from app.schemas.task_template import TaskTemplateCreateRequest, TaskTemplateRead
from app.utils.enums import ActorType, AuditAction, PrimaryContextType


class TaskTemplateServiceError(Exception):
    pass


class TaskTemplateNotFoundError(TaskTemplateServiceError):
    pass


class ProjectNotFoundForTemplateError(TaskTemplateServiceError):
    pass


def create_template(
    db: Session, request: TaskTemplateCreateRequest, current_user: User
) -> TaskTemplateRead:
    template = TaskTemplate(
        name=request.name, description=request.description, created_by=current_user.id
    )
    db.add(template)
    db.flush()

    for index, item in enumerate(request.items):
        db.add(
            TaskTemplateItem(
                template_id=template.id,
                title=item.title,
                priority=item.priority,
                sequence=index,
                relative_due_days=item.relative_due_days,
            )
        )
    db.flush()

    record_event(
        db,
        entity_type="task_template",
        entity_id=template.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        extra_data={"item_count": len(request.items)},
    )
    db.commit()

    repo = TaskTemplateRepository(db)
    return TaskTemplateRead.model_validate(repo.get_with_items(template.id))


def list_templates(db: Session) -> list[TaskTemplateRead]:
    repo = TaskTemplateRepository(db)
    return [TaskTemplateRead.model_validate(t) for t in repo.list_active()]


def get_template(db: Session, template_id: uuid.UUID) -> TaskTemplateRead:
    repo = TaskTemplateRepository(db)
    template = repo.get_with_items(template_id)
    if template is None:
        raise TaskTemplateNotFoundError(f"Task template {template_id} not found")
    return TaskTemplateRead.model_validate(template)


def apply_template_to_project(
    db: Session, template_id: uuid.UUID, project_id: uuid.UUID, current_user: User
) -> list[TaskRead]:
    template_repo = TaskTemplateRepository(db)
    template = template_repo.get_with_items(template_id)
    if template is None:
        raise TaskTemplateNotFoundError(f"Task template {template_id} not found")

    project_repo = ProjectRepository(db)
    project = project_repo.get(project_id)
    if project is None:
        raise ProjectNotFoundForTemplateError(f"Project {project_id} not found")

    created_tasks: list[Task] = []
    base_date = project.created_at.date()

    for item in template.items:
        due_date = (
            base_date + timedelta(days=item.relative_due_days)
            if item.relative_due_days is not None
            else None
        )
        task = Task(
            party_id=project.party_id,
            project_id=project.id,
            primary_context_type=PrimaryContextType.PROJECT,
            title=item.title,
            priority=item.priority,
            due_date=due_date,
            created_by=current_user.id,
        )
        db.add(task)
        created_tasks.append(task)

    db.flush()

    record_event(
        db,
        entity_type="project",
        entity_id=project.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        extra_data={
            "reason": "task_template_applied",
            "template_id": str(template_id),
            "template_name": template.name,
            "task_count": len(created_tasks),
        },
    )
    db.commit()

    return [TaskRead.model_validate(t) for t in created_tasks]
