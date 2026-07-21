import uuid
from datetime import date, timedelta

import pytest

from app.core.security import hash_password
from app.models.user import User
from app.schemas.lead import LeadCreateRequest
from app.schemas.party import PersonInput
from app.schemas.payment import PaymentCreateRequest, PaymentUpdateRequest
from app.schemas.project import ProjectCreateRequest
from app.services.lead_service import create_lead
from app.services.payment_service import (
    PaymentNotFoundError,
    ProjectNotFoundForPaymentError,
    archive_payment,
    create_payment,
    list_payments,
    update_payment,
)
from app.services.project_service import create_project
from app.utils.enums import PaymentStatus


def make_user(db) -> User:
    user = User(
        name="Test User",
        email_raw="user@example.com",
        email_normalized="user@example.com",
        password_hash=hash_password("pw"),
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


def make_project(db, user):
    created = create_lead(
        db,
        LeadCreateRequest(person=PersonInput(first_name="Avi", last_name="Katz"), source="x"),
        user,
    )
    return create_project(db, ProjectCreateRequest(party_id=created.lead.party_id, name="Reno"), user)


class TestPayments:
    def test_create_and_list_payment(self, db):
        user = make_user(db)
        project = make_project(db, user)

        payment = create_payment(
            db,
            PaymentCreateRequest(
                project_id=project.id,
                amount=1500,
                due_date=date.today() + timedelta(days=10),
                invoice_number="INV-1",
            ),
            user,
        )
        assert payment.status == PaymentStatus.OPEN
        assert payment.is_overdue is False
        assert payment.project_name == "Reno"

        payments = list_payments(db, project_id=project.id)
        assert len(payments) == 1
        assert payments[0].invoice_number == "INV-1"

    def test_overdue_is_derived_from_due_date(self, db):
        user = make_user(db)
        project = make_project(db, user)

        payment = create_payment(
            db,
            PaymentCreateRequest(
                project_id=project.id, amount=200, due_date=date.today() - timedelta(days=3)
            ),
            user,
        )
        assert payment.is_overdue is True

        paid = update_payment(db, payment.id, PaymentUpdateRequest(status=PaymentStatus.PAID), user)
        assert paid.is_overdue is False

    def test_create_with_missing_project_raises(self, db):
        user = make_user(db)
        with pytest.raises(ProjectNotFoundForPaymentError):
            create_payment(
                db,
                PaymentCreateRequest(project_id=uuid.uuid4(), amount=100, due_date=date.today()),
                user,
            )

    def test_update_missing_payment_raises(self, db):
        user = make_user(db)
        with pytest.raises(PaymentNotFoundError):
            update_payment(db, uuid.uuid4(), PaymentUpdateRequest(amount=50), user)

    def test_archive_hides_payment_from_list(self, db):
        user = make_user(db)
        project = make_project(db, user)
        payment = create_payment(
            db, PaymentCreateRequest(project_id=project.id, amount=300, due_date=date.today()), user
        )

        archived = archive_payment(db, payment.id, user)
        assert archived.archived_at is not None
        assert list_payments(db, project_id=project.id) == []
