import uuid
from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.models.payment import Payment
from app.models.project import Project
from app.repositories.payment_repository import PaymentRepository
from app.repositories.project_repository import ProjectRepository
from app.schemas.payment import PaymentCreateRequest, PaymentRead, PaymentUpdateRequest
from app.models.user import User
from app.utils.enums import ActorType, AuditAction, PaymentStatus


class PaymentServiceError(Exception):
    pass


class PaymentNotFoundError(PaymentServiceError):
    pass


class ProjectNotFoundForPaymentError(PaymentServiceError):
    pass


def _to_read(payment: Payment, project: Project | None) -> PaymentRead:
    is_overdue = payment.status == PaymentStatus.OPEN and payment.due_date < date.today()
    return PaymentRead(
        id=payment.id,
        project_id=payment.project_id,
        project_name=project.name if project else None,
        amount=payment.amount,
        due_date=payment.due_date,
        status=payment.status,
        is_overdue=is_overdue,
        invoice_number=payment.invoice_number,
        note=payment.note,
        created_at=payment.created_at,
        archived_at=payment.archived_at,
    )


def create_payment(db: Session, request: PaymentCreateRequest, current_user: User) -> PaymentRead:
    project_repo = ProjectRepository(db)
    project = project_repo.get(request.project_id)
    if project is None:
        raise ProjectNotFoundForPaymentError(f"Project {request.project_id} not found")

    payment = Payment(
        project_id=request.project_id,
        amount=request.amount,
        due_date=request.due_date,
        invoice_number=request.invoice_number,
        note=request.note,
        created_by=current_user.id,
    )
    db.add(payment)
    db.flush()

    record_event(
        db,
        entity_type="payment",
        entity_id=payment.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        extra_data={"project_id": str(payment.project_id), "amount": str(payment.amount)},
    )
    db.commit()

    return _to_read(payment, project)


def list_payments(db: Session, project_id: uuid.UUID | None = None) -> list[PaymentRead]:
    repo = PaymentRepository(db)
    project_repo = ProjectRepository(db)
    payments = repo.list_active(project_id=project_id)

    projects: dict[uuid.UUID, Project] = {}
    for payment in payments:
        if payment.project_id not in projects:
            projects[payment.project_id] = project_repo.get(payment.project_id)

    return [_to_read(payment, projects.get(payment.project_id)) for payment in payments]


def update_payment(
    db: Session, payment_id: uuid.UUID, request: PaymentUpdateRequest, current_user: User
) -> PaymentRead:
    repo = PaymentRepository(db)
    payment = repo.get(payment_id)
    if payment is None:
        raise PaymentNotFoundError(f"Payment {payment_id} not found")

    if request.amount is not None:
        payment.amount = request.amount
    if request.due_date is not None:
        payment.due_date = request.due_date
    if request.status is not None:
        payment.status = request.status
    if request.invoice_number is not None:
        payment.invoice_number = request.invoice_number
    if request.note is not None:
        payment.note = request.note
    db.flush()

    record_event(
        db,
        entity_type="payment",
        entity_id=payment.id,
        action=AuditAction.UPDATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()

    project_repo = ProjectRepository(db)
    return _to_read(payment, project_repo.get(payment.project_id))


def archive_payment(db: Session, payment_id: uuid.UUID, current_user: User) -> PaymentRead:
    repo = PaymentRepository(db)
    payment = repo.get(payment_id)
    if payment is None:
        raise PaymentNotFoundError(f"Payment {payment_id} not found")

    payment.archived_at = datetime.now(timezone.utc)
    db.flush()

    record_event(
        db,
        entity_type="payment",
        entity_id=payment.id,
        action=AuditAction.ARCHIVE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
    )
    db.commit()

    project_repo = ProjectRepository(db)
    return _to_read(payment, project_repo.get(payment.project_id))
