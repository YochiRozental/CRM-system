import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.meeting import MeetingCreateRequest, MeetingRead, MeetingUpdateRequest
from app.services.meeting_service import (
    MeetingNotFoundError,
    create_meeting,
    list_meetings,
    update_meeting,
)

router = APIRouter(prefix="/api/meetings", tags=["meetings"])


@router.post("", response_model=MeetingRead)
def create_meeting_endpoint(
    payload: MeetingCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("meetings", "create")),
) -> MeetingRead:
    return create_meeting(db, payload, current_user)


@router.get("", response_model=list[MeetingRead])
def list_meetings_endpoint(
    start: datetime,
    end: datetime,
    party_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    property_id: uuid.UUID | None = None,
    project_id: uuid.UUID | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("meetings", "read")),
) -> list[MeetingRead]:
    return list_meetings(
        db,
        start=start,
        end=end,
        party_id=party_id,
        lead_id=lead_id,
        property_id=property_id,
        project_id=project_id,
        current_user=current_user,
    )


@router.patch("/{meeting_id}", response_model=MeetingRead)
def update_meeting_endpoint(
    meeting_id: uuid.UUID,
    payload: MeetingUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("meetings", "update")),
) -> MeetingRead:
    try:
        return update_meeting(db, meeting_id, payload, current_user)
    except MeetingNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
