import uuid

from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.party import Party
from app.models.project import Project
from app.models.timeline import TimelineEvent
from app.models.user import User
from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreateRequest, ProjectRead, ProjectUpdateRequest
from app.services.party_service import to_party_read
from app.utils.enums import ActorType, AuditAction, ProjectStatus, PrimaryContextType


class ProjectServiceError(Exception):
    pass


class ProjectNotFoundError(ProjectServiceError):
    pass


def create_project(
    db: Session, request: ProjectCreateRequest, current_user: User
) -> ProjectRead:
    project = Project(
        party_id=request.party_id,
        lead_id=request.lead_id,
        name=request.name,
        description=request.description,
        status=ProjectStatus.PLANNING,
        created_by=current_user.id,
    )
    db.add(project)
    db.flush()

    db.add(
        TimelineEvent(
            party_id=request.party_id,
            lead_id=request.lead_id,
            project_id=project.id,
            primary_context_type=PrimaryContextType.PROJECT,
            event_type="project_created",
            description=f"Project '{request.name}' created",
            actor_type=ActorType.USER.value,
            actor_id=current_user.id,
        )
    )
    record_event(
        db,
        entity_type="project",
        entity_id=project.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()
    return _to_project_read(db, project)


def list_projects(db: Session, *, party_id: uuid.UUID | None = None) -> list[ProjectRead]:
    repo = ProjectRepository(db)
    projects = repo.list_active(party_id=party_id)
    return [_to_project_read(db, p) for p in projects]


def get_project(db: Session, project_id: uuid.UUID) -> ProjectRead:
    repo = ProjectRepository(db)
    project = repo.get(project_id)
    if project is None:
        raise ProjectNotFoundError(f"Project {project_id} not found")
    return _to_project_read(db, project)


def update_project(
    db: Session, project_id: uuid.UUID, request: ProjectUpdateRequest, current_user: User
) -> ProjectRead:
    repo = ProjectRepository(db)
    project = repo.get(project_id)
    if project is None:
        raise ProjectNotFoundError(f"Project {project_id} not found")

    changes_before: dict = {}
    changes_after: dict = {}

    if request.name is not None and request.name != project.name:
        changes_before["name"] = project.name
        project.name = request.name
        changes_after["name"] = request.name

    if request.description is not None and request.description != project.description:
        changes_before["description"] = project.description
        project.description = request.description
        changes_after["description"] = request.description

    db.flush()

    if changes_after:
        record_event(
            db,
            entity_type="project",
            entity_id=project.id,
            action=AuditAction.UPDATE,
            actor_type=ActorType.USER,
            actor_ref=str(current_user.id),
            actor_display_name=current_user.name,
            changes_before=changes_before,
            changes_after=changes_after,
        )
    db.commit()
    return _to_project_read(db, project)


def update_project_status(
    db: Session,
    project_id: uuid.UUID,
    new_status: ProjectStatus,
    current_user: User,
    reason: str | None = None,
) -> ProjectRead:
    repo = ProjectRepository(db)
    project = repo.get(project_id)
    if project is None:
        raise ProjectNotFoundError(f"Project {project_id} not found")

    old_status = project.status
    project.status = new_status
    db.flush()

    db.add(
        TimelineEvent(
            party_id=project.party_id,
            project_id=project.id,
            primary_context_type=PrimaryContextType.PROJECT,
            event_type="status_change",
            description=f"{old_status} -> {new_status}" + (f" ({reason})" if reason else ""),
            actor_type=ActorType.USER.value,
            actor_id=current_user.id,
        )
    )
    record_event(
        db,
        entity_type="project",
        entity_id=project.id,
        action=AuditAction.UPDATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        changes_before={"status": old_status.value if hasattr(old_status, "value") else old_status},
        changes_after={"status": new_status.value if hasattr(new_status, "value") else new_status},
    )
    db.commit()
    return _to_project_read(db, project)


def _to_project_read(db: Session, project: Project) -> ProjectRead:
    party = db.get(Party, project.party_id)
    return ProjectRead(
        id=project.id,
        party_id=project.party_id,
        lead_id=project.lead_id,
        name=project.name,
        description=project.description,
        status=project.status,
        created_at=project.created_at,
        updated_at=project.updated_at,
        archived_at=project.archived_at,
        party=to_party_read(db, party) if party else None,
    )
