import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.meeting import Meeting
from app.models.user import User
from app.permissions.service import user_can_view_all
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.meeting import MeetingCreateRequest, MeetingRead, MeetingUpdateRequest
from app.utils.enums import ActorType, AuditAction


class MeetingServiceError(Exception):
    pass


class MeetingNotFoundError(MeetingServiceError):
    pass


def create_meeting(db: Session, request: MeetingCreateRequest, current_user: User) -> MeetingRead:
    meeting = Meeting(
        title=request.title,
        description=request.description,
        location=request.location,
        start_time=request.start_time,
        end_time=request.end_time,
        party_id=request.party_id,
        lead_id=request.lead_id,
        property_id=request.property_id,
        project_id=request.project_id,
        assigned_user_id=request.assigned_user_id or current_user.id,
        created_by=current_user.id,
    )
    db.add(meeting)
    db.flush()

    record_event(
        db,
        entity_type="meeting",
        entity_id=meeting.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()
    return _to_meeting_read(db, meeting)


def list_meetings(
    db: Session,
    *,
    start: datetime,
    end: datetime,
    party_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    property_id: uuid.UUID | None = None,
    project_id: uuid.UUID | None = None,
    current_user: User | None = None,
) -> list[MeetingRead]:
    assigned_user_id = None
    if current_user is not None and not user_can_view_all(db, user=current_user):
        assigned_user_id = current_user.id

    repo = MeetingRepository(db)
    meetings = repo.list_in_range(
        start=start,
        end=end,
        assigned_user_id=assigned_user_id,
        party_id=party_id,
        lead_id=lead_id,
        property_id=property_id,
        project_id=project_id,
    )
    return [_to_meeting_read(db, m) for m in meetings]


def update_meeting(
    db: Session, meeting_id: uuid.UUID, request: MeetingUpdateRequest, current_user: User
) -> MeetingRead:
    repo = MeetingRepository(db)
    meeting = repo.get(meeting_id)
    if meeting is None:
        raise MeetingNotFoundError(f"Meeting {meeting_id} not found")

    changes_before: dict = {}
    changes_after: dict = {}
    editable_fields = ["title", "description", "location", "start_time", "end_time", "assigned_user_id"]
    for field in editable_fields:
        new_value = getattr(request, field)
        if new_value is None:
            continue
        old_value = getattr(meeting, field)
        if old_value == new_value:
            continue
        changes_before[field] = str(old_value) if old_value is not None else None
        changes_after[field] = str(new_value)
        setattr(meeting, field, new_value)

    db.flush()

    if changes_after:
        record_event(
            db,
            entity_type="meeting",
            entity_id=meeting.id,
            action=AuditAction.UPDATE,
            actor_type=ActorType.USER,
            actor_ref=str(current_user.id),
            actor_display_name=current_user.name,
            changes_before=changes_before,
            changes_after=changes_after,
        )
    db.commit()
    return _to_meeting_read(db, meeting)


def _to_meeting_read(db: Session, meeting: Meeting) -> MeetingRead:
    assigned_user = db.get(User, meeting.assigned_user_id) if meeting.assigned_user_id else None
    return MeetingRead(
        id=meeting.id,
        title=meeting.title,
        description=meeting.description,
        location=meeting.location,
        start_time=meeting.start_time,
        end_time=meeting.end_time,
        party_id=meeting.party_id,
        lead_id=meeting.lead_id,
        property_id=meeting.property_id,
        project_id=meeting.project_id,
        assigned_user_id=meeting.assigned_user_id,
        assigned_user_name=assigned_user.name if assigned_user else None,
    )
