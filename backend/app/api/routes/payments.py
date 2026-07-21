import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.payment import PaymentCreateRequest, PaymentRead, PaymentUpdateRequest
from app.services.payment_service import (
    PaymentNotFoundError,
    ProjectNotFoundForPaymentError,
    archive_payment,
    create_payment,
    list_payments,
    update_payment,
)

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.post("", response_model=PaymentRead)
def create_payment_endpoint(
    payload: PaymentCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments", "create")),
) -> PaymentRead:
    try:
        return create_payment(db, payload, current_user)
    except ProjectNotFoundForPaymentError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get(
    "",
    response_model=list[PaymentRead],
    dependencies=[Depends(require_permission("payments", "read"))],
)
def list_payments_endpoint(
    project_id: uuid.UUID | None = None, db: Session = Depends(get_db)
) -> list[PaymentRead]:
    return list_payments(db, project_id=project_id)


@router.patch("/{payment_id}", response_model=PaymentRead)
def update_payment_endpoint(
    payment_id: uuid.UUID,
    payload: PaymentUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments", "update")),
) -> PaymentRead:
    try:
        return update_payment(db, payment_id, payload, current_user)
    except PaymentNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/{payment_id}/archive", response_model=PaymentRead)
def archive_payment_endpoint(
    payment_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments", "archive")),
) -> PaymentRead:
    try:
        return archive_payment(db, payment_id, current_user)
    except PaymentNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
