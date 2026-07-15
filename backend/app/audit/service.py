"""Every meaningful create/update/archive anywhere in the system should go
through `record_event` so there is exactly one code path that writes to
`audit_events`."""
import uuid

from sqlalchemy.orm import Session

from app.models.audit import AuditEvent
from app.utils.enums import ActorType, AuditAction


def record_event(
    db: Session,
    *,
    entity_type: str,
    entity_id: uuid.UUID | None,
    action: AuditAction,
    actor_type: ActorType,
    actor_ref: str | None = None,
    actor_display_name: str | None = None,
    source_channel: str | None = None,
    correlation_id: uuid.UUID | None = None,
    changes_before: dict | None = None,
    changes_after: dict | None = None,
    extra_data: dict | None = None,
) -> AuditEvent:
    event = AuditEvent(
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        actor_type=actor_type,
        actor_ref=actor_ref,
        actor_display_name=actor_display_name,
        source_channel=source_channel,
        correlation_id=correlation_id,
        changes_before=changes_before,
        changes_after=changes_after,
        extra_data=extra_data,
    )
    db.add(event)
    db.flush()
    return event
