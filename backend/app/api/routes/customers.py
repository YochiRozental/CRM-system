import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.permissions.dependencies import require_permission
from app.schemas.customer import CustomerDetail, CustomerListItem
from app.services.customer_service import (
    CustomerNotFoundError,
    get_customer_detail,
    list_customers,
)

router = APIRouter(prefix="/api/customers", tags=["customers"])


@router.get(
    "",
    response_model=list[CustomerListItem],
    dependencies=[Depends(require_permission("parties", "read"))],
)
def list_customers_endpoint(db: Session = Depends(get_db)) -> list[CustomerListItem]:
    return list_customers(db)


@router.get(
    "/{party_id}",
    response_model=CustomerDetail,
    dependencies=[Depends(require_permission("parties", "read"))],
)
def get_customer_endpoint(party_id: uuid.UUID, db: Session = Depends(get_db)) -> CustomerDetail:
    try:
        return get_customer_detail(db, party_id)
    except CustomerNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
