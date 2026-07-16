import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.lead import (
    LeadConvertRequest,
    LeadCreateRequest,
    LeadCreateResponse,
    LeadRead,
    LeadStatusUpdateRequest,
    LeadUpdateRequest,
    TimelineEventRead,
)
from app.services.lead_service import (
    InvalidLeadRequestError,
    LeadNotFoundError,
    convert_lead_to_customer,
    create_lead,
    get_lead,
    get_lead_timeline,
    list_leads,
    update_lead_details,
    update_lead_status,
)
from app.utils.enums import LeadStatus

router = APIRouter(prefix="/api/leads", tags=["leads"])


@router.post("", response_model=LeadCreateResponse)
def create_lead_endpoint(
    payload: LeadCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("leads", "create")),
) -> LeadCreateResponse:
    try:
        return create_lead(db, payload, current_user)
    except InvalidLeadRequestError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("", response_model=list[LeadRead])
def list_leads_endpoint(
    status_filter: LeadStatus | None = None,
    assigned_user_id: uuid.UUID | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("leads", "read")),
) -> list[LeadRead]:
    return list_leads(
        db, status=status_filter, assigned_user_id=assigned_user_id, current_user=current_user
    )


@router.get(
    "/{lead_id}",
    response_model=LeadRead,
    dependencies=[Depends(require_permission("leads", "read"))],
)
def get_lead_endpoint(lead_id: uuid.UUID, db: Session = Depends(get_db)) -> LeadRead:
    try:
        return get_lead(db, lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get(
    "/{lead_id}/timeline",
    response_model=list[TimelineEventRead],
    dependencies=[Depends(require_permission("timeline", "read"))],
)
def get_lead_timeline_endpoint(
    lead_id: uuid.UUID, db: Session = Depends(get_db)
) -> list[TimelineEventRead]:
    return get_lead_timeline(db, lead_id)


@router.patch("/{lead_id}", response_model=LeadRead)
def update_lead_details_endpoint(
    lead_id: uuid.UUID,
    payload: LeadUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("leads", "update")),
) -> LeadRead:
    try:
        return update_lead_details(db, lead_id, payload, current_user)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/{lead_id}/status", response_model=LeadRead)
def update_lead_status_endpoint(
    lead_id: uuid.UUID,
    payload: LeadStatusUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("leads", "update")),
) -> LeadRead:
    try:
        return update_lead_status(
            db, lead_id, payload.status, current_user, reason=payload.reason
        )
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/{lead_id}/convert", response_model=LeadRead)
def convert_lead_endpoint(
    lead_id: uuid.UUID,
    payload: LeadConvertRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("leads", "update")),
) -> LeadRead:
    try:
        return convert_lead_to_customer(db, lead_id, current_user, request=payload)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
