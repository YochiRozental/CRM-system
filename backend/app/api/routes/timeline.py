import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.timeline import NoteCreateRequest, TimelineEventReadFull
from app.services.timeline_service import create_note, list_timeline_for_context

router = APIRouter(prefix="/api/timeline", tags=["timeline"])


@router.post("/notes", response_model=TimelineEventReadFull)
def create_note_endpoint(
    payload: NoteCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("timeline", "read")),
) -> TimelineEventReadFull:
    return create_note(db, payload, current_user)


@router.get(
    "",
    response_model=list[TimelineEventReadFull],
    dependencies=[Depends(require_permission("timeline", "read"))],
)
def list_timeline_endpoint(
    party_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    property_id: uuid.UUID | None = None,
    project_id: uuid.UUID | None = None,
    db: Session = Depends(get_db),
) -> list[TimelineEventReadFull]:
    return list_timeline_for_context(
        db, party_id=party_id, lead_id=lead_id, property_id=property_id, project_id=project_id
    )
