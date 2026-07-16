import uuid

from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.party import Party
from app.models.property import PartyPropertyLink, Property, ProjectPropertyLink
from app.models.user import User
from app.repositories.project_property_link_repository import ProjectPropertyLinkRepository
from app.repositories.property_repository import PartyPropertyLinkRepository, PropertyRepository
from app.schemas.property import (
    PartyPropertyLinkCreateRequest,
    PartyPropertyLinkRead,
    ProjectPropertyLinkCreateRequest,
    ProjectPropertyLinkRead,
    PropertyCreateRequest,
    PropertyRead,
    PropertyUpdateRequest,
)
from app.services.party_service import to_party_read
from app.utils.enums import ActorType, AuditAction


class PropertyServiceError(Exception):
    pass


class PropertyNotFoundError(PropertyServiceError):
    pass


def create_property(
    db: Session, request: PropertyCreateRequest, current_user: User
) -> PropertyRead:
    prop = Property(
        name=request.name,
        property_type=request.property_type,
        address=request.address,
        city=request.city,
        authority=request.authority,
        gush=request.gush,
        helka=request.helka,
        sub_helka=request.sub_helka,
        plan_number=request.plan_number,
        ownership_status=request.ownership_status,
        planning_info=request.planning_info,
        physical_info=request.physical_info,
        created_by=current_user.id,
    )
    db.add(prop)
    db.flush()

    record_event(
        db,
        entity_type="property",
        entity_id=prop.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()
    return PropertyRead.model_validate(prop)


def list_properties(db: Session) -> list[PropertyRead]:
    repo = PropertyRepository(db)
    return [PropertyRead.model_validate(p) for p in repo.list_active()]


def get_property(db: Session, property_id: uuid.UUID) -> PropertyRead:
    repo = PropertyRepository(db)
    prop = repo.get(property_id)
    if prop is None:
        raise PropertyNotFoundError(f"Property {property_id} not found")
    return PropertyRead.model_validate(prop)


def update_property(
    db: Session, property_id: uuid.UUID, request: PropertyUpdateRequest, current_user: User
) -> PropertyRead:
    repo = PropertyRepository(db)
    prop = repo.get(property_id)
    if prop is None:
        raise PropertyNotFoundError(f"Property {property_id} not found")

    changes_before: dict = {}
    changes_after: dict = {}
    editable_fields = [
        "name", "property_type", "address", "city", "authority",
        "gush", "helka", "sub_helka", "plan_number", "ownership_status",
        "planning_info", "physical_info",
    ]
    for field in editable_fields:
        new_value = getattr(request, field)
        if new_value is None:
            continue
        old_value = getattr(prop, field)
        if old_value == new_value:
            continue
        changes_before[field] = str(old_value) if old_value is not None else None
        changes_after[field] = str(new_value)
        setattr(prop, field, new_value)

    db.flush()

    if changes_after:
        record_event(
            db,
            entity_type="property",
            entity_id=prop.id,
            action=AuditAction.UPDATE,
            actor_type=ActorType.USER,
            actor_ref=str(current_user.id),
            actor_display_name=current_user.name,
            changes_before=changes_before,
            changes_after=changes_after,
        )
    db.commit()
    return PropertyRead.model_validate(prop)


def get_property_links(db: Session, property_id: uuid.UUID) -> list[PartyPropertyLinkRead]:
    repo = PartyPropertyLinkRepository(db)
    links = repo.list_for_property(property_id)
    result = []
    for link in links:
        party = db.get(Party, link.party_id)
        result.append(
            PartyPropertyLinkRead(
                id=link.id,
                party_id=link.party_id,
                property_id=link.property_id,
                relation_type=link.relation_type,
                ownership_percent=float(link.ownership_percent) if link.ownership_percent else None,
                verified=link.verified,
                party=to_party_read(db, party) if party else None,
            )
        )
    return result


def link_party_to_property(
    db: Session, request: PartyPropertyLinkCreateRequest, current_user: User
) -> PartyPropertyLinkRead:
    link = PartyPropertyLink(
        party_id=request.party_id,
        property_id=request.property_id,
        relation_type=request.relation_type,
        ownership_percent=request.ownership_percent,
        start_date=request.start_date,
        notes=request.notes,
        created_by=current_user.id,
    )
    db.add(link)
    db.flush()

    record_event(
        db,
        entity_type="party_property_link",
        entity_id=link.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        extra_data={"party_id": str(request.party_id), "property_id": str(request.property_id)},
    )
    db.commit()

    party = db.get(Party, link.party_id)
    return PartyPropertyLinkRead(
        id=link.id,
        party_id=link.party_id,
        property_id=link.property_id,
        relation_type=link.relation_type,
        ownership_percent=float(link.ownership_percent) if link.ownership_percent else None,
        verified=link.verified,
        party=to_party_read(db, party) if party else None,
    )


class DuplicateProjectPropertyLinkError(PropertyServiceError):
    pass


def link_project_to_property(
    db: Session, request: ProjectPropertyLinkCreateRequest, current_user: User
) -> ProjectPropertyLinkRead:
    repo = ProjectPropertyLinkRepository(db)
    existing = [
        link
        for link in repo.list_for_project(request.project_id)
        if link.property_id == request.property_id
    ]
    if existing:
        raise DuplicateProjectPropertyLinkError(
            f"Project {request.project_id} is already linked to property {request.property_id}"
        )

    link = ProjectPropertyLink(
        project_id=request.project_id,
        property_id=request.property_id,
        notes=request.notes,
        created_by=current_user.id,
    )
    db.add(link)
    db.flush()

    record_event(
        db,
        entity_type="project_property_link",
        entity_id=link.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        extra_data={"project_id": str(request.project_id), "property_id": str(request.property_id)},
    )
    db.commit()
    return _to_project_property_link_read(db, link)


def get_properties_for_project(db: Session, project_id: uuid.UUID) -> list[ProjectPropertyLinkRead]:
    repo = ProjectPropertyLinkRepository(db)
    return [_to_project_property_link_read(db, link) for link in repo.list_for_project(project_id)]


def get_projects_for_property(db: Session, property_id: uuid.UUID) -> list[ProjectPropertyLinkRead]:
    repo = ProjectPropertyLinkRepository(db)
    return [_to_project_property_link_read(db, link) for link in repo.list_for_property(property_id)]


def _to_project_property_link_read(db: Session, link: ProjectPropertyLink) -> ProjectPropertyLinkRead:
    from app.models.project import Project

    prop = db.get(Property, link.property_id)
    project = db.get(Project, link.project_id)
    return ProjectPropertyLinkRead(
        id=link.id,
        project_id=link.project_id,
        property_id=link.property_id,
        notes=link.notes,
        property=PropertyRead.model_validate(prop) if prop else None,
        project_name=project.name if project else None,
    )
