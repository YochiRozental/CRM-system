import pytest
from sqlalchemy.exc import IntegrityError

from app.models.lead import Lead
from app.models.party import Party
from app.models.timeline import Task, TimelineEvent
from app.utils.enums import LeadStatus, PartyType, PrimaryContextType


def make_party(db) -> Party:
    party = Party(party_type=PartyType.PERSON)
    db.add(party)
    db.flush()
    return party


def make_lead(db, party) -> Lead:
    lead = Lead(party_id=party.id, status=LeadStatus.NEW)
    db.add(lead)
    db.flush()
    return lead


class TestTimelineEventContextConstraints:
    def test_no_context_at_all_rejected(self, db):
        event = TimelineEvent(
            primary_context_type=PrimaryContextType.PARTY,
            event_type="note",
            actor_type="user",
        )
        db.add(event)
        with pytest.raises(IntegrityError):
            db.flush()

    def test_party_only_context_accepted(self, db):
        party = make_party(db)
        event = TimelineEvent(
            party_id=party.id,
            primary_context_type=PrimaryContextType.PARTY,
            event_type="note",
            actor_type="user",
        )
        db.add(event)
        db.flush()  # should not raise

    def test_party_and_lead_together_accepted(self, db):
        party = make_party(db)
        lead = make_lead(db, party)
        event = TimelineEvent(
            party_id=party.id,
            lead_id=lead.id,
            primary_context_type=PrimaryContextType.LEAD,
            event_type="status_change",
            actor_type="user",
        )
        db.add(event)
        db.flush()  # multiple simultaneous contexts must be allowed

    def test_primary_context_type_must_match_a_populated_fk(self, db):
        party = make_party(db)
        # primary_context_type says 'lead' but no lead_id is set
        event = TimelineEvent(
            party_id=party.id,
            primary_context_type=PrimaryContextType.LEAD,
            event_type="note",
            actor_type="user",
        )
        db.add(event)
        with pytest.raises(IntegrityError):
            db.flush()


class TestTaskContextConstraints:
    def test_no_context_at_all_rejected(self, db):
        task = Task(primary_context_type=PrimaryContextType.PARTY, title="Follow up")
        db.add(task)
        with pytest.raises(IntegrityError):
            db.flush()

    def test_property_only_context_accepted(self, db):
        from app.models.property import Property

        prop = Property(name="Test plot")
        db.add(prop)
        db.flush()
        task = Task(
            property_id=prop.id,
            primary_context_type=PrimaryContextType.PROPERTY,
            title="Site visit",
        )
        db.add(task)
        db.flush()  # should not raise

    def test_primary_context_mismatch_rejected(self, db):
        party = make_party(db)
        task = Task(
            party_id=party.id,
            primary_context_type=PrimaryContextType.PROPERTY,  # no property_id set
            title="Bad task",
        )
        db.add(task)
        with pytest.raises(IntegrityError):
            db.flush()
