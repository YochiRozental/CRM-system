import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.lead_message import LeadMessageCreateRequest, LeadMessageRead
from app.services.lead_message_service import create_lead_message, list_lead_messages
from app.services.lead_service import LeadNotFoundError

router = APIRouter(prefix="/api/leads", tags=["lead-messages"])


@router.get(
    "/{lead_id}/messages",
    response_model=list[LeadMessageRead],
)
def list_lead_messages_endpoint(
    lead_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("leads", "read")),
) -> list[LeadMessageRead]:
    try:
        return list_lead_messages(db, lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post(
    "/{lead_id}/messages",
    response_model=LeadMessageRead,
)
def create_lead_message_endpoint(
    lead_id: uuid.UUID,
    payload: LeadMessageCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("leads", "read")),
) -> LeadMessageRead:
    try:
        return create_lead_message(db, lead_id, payload.body, current_user)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
