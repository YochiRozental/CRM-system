import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.timeline import TimelineEvent
from app.models.user import User
from app.schemas.timeline import NoteCreateRequest, TimelineEventReadFull
from app.utils.enums import ActorType


def create_note(db: Session, request: NoteCreateRequest, current_user: User) -> TimelineEventReadFull:
    event = TimelineEvent(
        party_id=request.party_id,
        lead_id=request.lead_id,
        property_id=request.property_id,
        project_id=request.project_id,
        primary_context_type=request.primary_context_type,
        event_type="note",
        description=request.text,
        actor_type=ActorType.USER.value,
        actor_id=current_user.id,
    )
    db.add(event)
    db.commit()
    return TimelineEventReadFull.model_validate(event)


def list_timeline_for_context(
    db: Session,
    *,
    party_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    property_id: uuid.UUID | None = None,
    project_id: uuid.UUID | None = None,
) -> list[TimelineEventReadFull]:
    stmt = select(TimelineEvent)
    if party_id:
        stmt = stmt.where(TimelineEvent.party_id == party_id)
    if lead_id:
        stmt = stmt.where(TimelineEvent.lead_id == lead_id)
    if property_id:
        stmt = stmt.where(TimelineEvent.property_id == property_id)
    if project_id:
        stmt = stmt.where(TimelineEvent.project_id == project_id)
    stmt = stmt.order_by(TimelineEvent.created_at.asc())
    events = list(db.execute(stmt).scalars().all())
    return [TimelineEventReadFull.model_validate(e) for e in events]
