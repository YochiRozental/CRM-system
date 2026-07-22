import pytest

from app.core.security import hash_password
from app.models.lead import Lead
from app.models.party import Party
from app.models.user import User
from app.services.lead_message_service import create_lead_message, list_lead_messages
from app.services.lead_service import LeadNotFoundError
from app.utils.enums import LeadStatus, PartyType


def make_user(db, name="Test User", email="user@example.com") -> User:
    user = User(
        name=name,
        email_raw=email,
        email_normalized=email,
        password_hash=hash_password("pw"),
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


def make_lead(db) -> Lead:
    party = Party(party_type=PartyType.PERSON)
    db.add(party)
    db.flush()
    lead = Lead(party_id=party.id, status=LeadStatus.NEW)
    db.add(lead)
    db.flush()
    db.commit()
    return lead


class TestLeadMessages:
    def test_create_and_list_in_order(self, db):
        user = make_user(db)
        lead = make_lead(db)

        first = create_lead_message(db, lead.id, "שלום, בודקים את הליד", user)
        second = create_lead_message(db, lead.id, "עדכון נוסף", user)

        messages = list_lead_messages(db, lead.id)
        assert [m.id for m in messages] == [first.id, second.id]
        assert messages[0].author_name == "Test User"
        assert messages[0].body == "שלום, בודקים את הליד"

    def test_list_scoped_to_lead(self, db):
        user = make_user(db)
        lead_a = make_lead(db)
        lead_b = make_lead(db)

        create_lead_message(db, lead_a.id, "message for A", user)

        assert len(list_lead_messages(db, lead_a.id)) == 1
        assert list_lead_messages(db, lead_b.id) == []

    def test_unknown_lead_raises(self, db):
        user = make_user(db)
        with pytest.raises(LeadNotFoundError):
            create_lead_message(db, "00000000-0000-0000-0000-000000000000", "hi", user)
        with pytest.raises(LeadNotFoundError):
            list_lead_messages(db, "00000000-0000-0000-0000-000000000000")
