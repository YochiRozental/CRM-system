import uuid

from sqlalchemy import select

from app.audit.service import record_event
from app.models.audit import AuditEvent
from app.utils.enums import ActorType, AuditAction


class TestAuditEventCreation:
    def test_user_actor(self, db):
        event = record_event(
            db,
            entity_type="lead",
            entity_id=uuid.uuid4(),
            action=AuditAction.CREATE,
            actor_type=ActorType.USER,
            actor_ref="user-123",
            actor_display_name="Dana Levi",
        )
        db.commit()
        fetched = db.get(AuditEvent, event.id)
        assert fetched is not None
        assert fetched.actor_type == ActorType.USER
        assert fetched.action == AuditAction.CREATE

    def test_ai_agent_actor(self, db):
        event = record_event(
            db,
            entity_type="lead",
            entity_id=uuid.uuid4(),
            action=AuditAction.UPDATE,
            actor_type=ActorType.AI_AGENT,
            actor_ref="kobi-agent-v1",
            actor_display_name="Kobi",
            source_channel="whatsapp",
        )
        db.commit()
        fetched = db.get(AuditEvent, event.id)
        assert fetched.actor_type == ActorType.AI_AGENT
        assert fetched.source_channel == "whatsapp"

    def test_system_automation_actor(self, db):
        event = record_event(
            db,
            entity_type="lead",
            entity_id=uuid.uuid4(),
            action=AuditAction.UPDATE,
            actor_type=ActorType.SYSTEM_AUTOMATION,
            actor_ref="automation:lead-followup-timer",
        )
        db.commit()
        assert db.get(AuditEvent, event.id).actor_type == ActorType.SYSTEM_AUTOMATION

    def test_integration_actor(self, db):
        event = record_event(
            db,
            entity_type="party",
            entity_id=uuid.uuid4(),
            action=AuditAction.CREATE,
            actor_type=ActorType.INTEGRATION,
            actor_ref="whatsapp-business-api",
            source_channel="whatsapp",
        )
        db.commit()
        assert db.get(AuditEvent, event.id).actor_type == ActorType.INTEGRATION

    def test_scheduled_job_actor(self, db):
        event = record_event(
            db,
            entity_type="lead",
            entity_id=uuid.uuid4(),
            action=AuditAction.ARCHIVE,
            actor_type=ActorType.SCHEDULED_JOB,
            actor_ref="nightly-archival-job",
        )
        db.commit()
        assert db.get(AuditEvent, event.id).actor_type == ActorType.SCHEDULED_JOB

    def test_no_hard_fk_on_actor_ref_allows_arbitrary_string(self, db):
        # actor_ref intentionally has no FK - any of these strings must be
        # accepted without needing a matching row anywhere.
        event = record_event(
            db,
            entity_type="lead",
            entity_id=None,
            action=AuditAction.LOGIN_FAILED,
            actor_type=ActorType.USER,
            actor_ref="unregistered-email@example.com",
        )
        db.commit()
        assert db.get(AuditEvent, event.id).actor_ref == "unregistered-email@example.com"

    def test_before_after_changes_are_stored(self, db):
        event = record_event(
            db,
            entity_type="lead",
            entity_id=uuid.uuid4(),
            action=AuditAction.UPDATE,
            actor_type=ActorType.USER,
            changes_before={"status": "new"},
            changes_after={"status": "in_progress"},
            correlation_id=uuid.uuid4(),
            extra_data={"reason": "manual review"},
        )
        db.commit()
        fetched = db.get(AuditEvent, event.id)
        assert fetched.changes_before == {"status": "new"}
        assert fetched.changes_after == {"status": "in_progress"}
        assert fetched.extra_data == {"reason": "manual review"}
