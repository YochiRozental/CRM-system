import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.models.lead_message import LeadMessage
from app.models.user import User
from app.schemas.lead_message import LeadMessageRead
from app.services.lead_service import LeadNotFoundError


def _to_read(message: LeadMessage, author_name: str | None) -> LeadMessageRead:
    return LeadMessageRead(
        id=message.id,
        lead_id=message.lead_id,
        author_user_id=message.author_user_id,
        author_name=author_name,
        body=message.body,
        created_at=message.created_at,
    )


def create_lead_message(db: Session, lead_id: uuid.UUID, body: str, current_user: User) -> LeadMessageRead:
    if db.get(Lead, lead_id) is None:
        raise LeadNotFoundError(f"Lead {lead_id} not found")

    message = LeadMessage(lead_id=lead_id, author_user_id=current_user.id, body=body)
    db.add(message)
    db.commit()
    return _to_read(message, current_user.name)


def list_lead_messages(db: Session, lead_id: uuid.UUID) -> list[LeadMessageRead]:
    if db.get(Lead, lead_id) is None:
        raise LeadNotFoundError(f"Lead {lead_id} not found")

    stmt = (
        select(LeadMessage, User.name)
        .join(User, User.id == LeadMessage.author_user_id)
        .where(LeadMessage.lead_id == lead_id, LeadMessage.archived_at.is_(None))
        .order_by(LeadMessage.created_at.asc())
    )
    rows = db.execute(stmt).all()
    return [_to_read(message, author_name) for message, author_name in rows]
