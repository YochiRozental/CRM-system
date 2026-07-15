from datetime import datetime, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.lead import Lead
from app.models.party import Party
from app.utils.enums import LeadStatus, PartyType


class TestSoftArchive:
    def test_archiving_sets_archived_at_and_row_remains_queryable(self, db):
        party = Party(party_type=PartyType.PERSON)
        db.add(party)
        db.flush()

        assert party.is_archived is False

        party.archived_at = datetime.now(timezone.utc)
        db.flush()

        fetched = db.get(Party, party.id)
        assert fetched is not None  # row still exists - not physically deleted
        assert fetched.is_archived is True

    def test_hard_delete_is_blocked_when_dependents_exist(self, db):
        party = Party(party_type=PartyType.PERSON)
        db.add(party)
        db.flush()

        lead = Lead(party_id=party.id, status=LeadStatus.NEW)
        db.add(lead)
        db.flush()
        db.commit()

        db.delete(party)
        with pytest.raises(IntegrityError):
            # ON DELETE RESTRICT on leads.party_id must block this
            db.flush()

    def test_hard_delete_succeeds_only_once_dependents_are_gone(self, db):
        party = Party(party_type=PartyType.PERSON)
        db.add(party)
        db.flush()
        party_id = party.id
        db.delete(party)
        db.flush()  # no dependents -> should succeed

        assert db.get(Party, party_id) is None
