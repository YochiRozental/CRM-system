import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.utils.enums import PaymentStatus


class PaymentCreateRequest(BaseModel):
    project_id: uuid.UUID
    amount: Decimal
    due_date: date
    invoice_number: str | None = None
    note: str | None = None


class PaymentUpdateRequest(BaseModel):
    amount: Decimal | None = None
    due_date: date | None = None
    status: PaymentStatus | None = None
    invoice_number: str | None = None
    note: str | None = None


class PaymentRead(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    project_name: str | None = None
    amount: Decimal
    due_date: date
    status: PaymentStatus
    is_overdue: bool = False
    invoice_number: str | None
    note: str | None
    created_at: datetime
    archived_at: datetime | None

    model_config = {"from_attributes": True}
