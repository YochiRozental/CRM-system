from datetime import date, datetime, timezone

from app.core.security import hash_password
from app.models.user import User
from app.schemas.lead import LeadCreateRequest
from app.schemas.meeting import MeetingCreateRequest
from app.schemas.party import PersonInput
from app.schemas.preferences import WorkBoardPreferencesUpdateRequest
from app.schemas.task import TaskCreateRequest
from app.services.calendar_service import get_work_board
from app.services.lead_service import create_lead
from app.services.meeting_service import create_meeting
from app.services.preferences_service import (
    get_or_create_preferences,
    get_preferences_read,
    update_preferences,
)
from app.services.task_service import create_task
from app.utils.enums import PrimaryContextType


def make_user(db) -> User:
    user = User(
        name="Test User",
        email_raw="user@example.com",
        email_normalized="user@example.com",
        password_hash=hash_password("pw"),
    )
    db.add(user)
    db.commit()
    return user


class TestPreferencesDefaults:
    def test_defaults_are_created_on_first_access(self, db):
        user = make_user(db)
        prefs = get_preferences_read(db, user)
        assert prefs.show_tasks is True
        assert prefs.show_meetings is True
        assert prefs.show_leads is True
        assert prefs.task_date_field == "due_date"
        assert prefs.lead_date_field == "reminder_date"

    def test_get_or_create_is_idempotent(self, db):
        user = make_user(db)
        first = get_or_create_preferences(db, user)
        second = get_or_create_preferences(db, user)
        assert first.user_id == second.user_id


class TestPreferencesUpdate:
    def test_partial_update_only_changes_given_fields(self, db):
        user = make_user(db)
        updated = update_preferences(db, user, WorkBoardPreferencesUpdateRequest(show_meetings=False))
        assert updated.show_meetings is False
        assert updated.show_tasks is True  # untouched

    def test_update_date_field_choices(self, db):
        user = make_user(db)
        updated = update_preferences(
            db,
            user,
            WorkBoardPreferencesUpdateRequest(task_date_field="created_at", lead_date_field="created_at"),
        )
        assert updated.task_date_field == "created_at"
        assert updated.lead_date_field == "created_at"


class TestWorkBoardRespectsPreferences:
    def test_disabling_a_source_removes_it_from_board(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="A", last_name="A"), source="x", reminder_date=date(2026, 7, 16),
                assigned_user_id=user.id,
            ),
            user,
        )
        create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Task",
                due_date=date(2026, 7, 16),
                assigned_user_id=user.id,
            ),
            user,
        )
        create_meeting(
            db,
            MeetingCreateRequest(title="Meeting", start_time=datetime(2026, 7, 16, 10, 0, tzinfo=timezone.utc)),
            user,
        )

        full_board = get_work_board(db, start_date=date(2026, 7, 16), end_date=date(2026, 7, 16), current_user=user)
        assert sorted(i.item_type for i in full_board) == ["lead", "meeting", "task"]

        update_preferences(
            db, user, WorkBoardPreferencesUpdateRequest(show_leads=False, show_meetings=False)
        )
        filtered_board = get_work_board(
            db, start_date=date(2026, 7, 16), end_date=date(2026, 7, 16), current_user=user
        )
        assert [i.item_type for i in filtered_board] == ["task"]

    def test_lead_date_field_switch_changes_placement(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="A", last_name="A"),
                source="x",
                reminder_date=date(2030, 1, 1),
                assigned_user_id=user.id,
            ),
            user,
        )
        creation_day = created.lead.created_at.date()

        board_by_reminder = get_work_board(
            db, start_date=creation_day, end_date=creation_day, current_user=user
        )
        assert board_by_reminder == []

        board_on_reminder_date = get_work_board(
            db, start_date=date(2030, 1, 1), end_date=date(2030, 1, 1), current_user=user
        )
        assert len(board_on_reminder_date) == 1

        update_preferences(db, user, WorkBoardPreferencesUpdateRequest(lead_date_field="created_at"))
        board_by_created = get_work_board(
            db, start_date=creation_day, end_date=creation_day, current_user=user
        )
        assert len(board_by_created) == 1

    def test_task_date_field_switch_changes_placement(self, db):
        user = make_user(db)
        created = create_lead(
            db, LeadCreateRequest(person=PersonInput(first_name="A", last_name="A"), source="x", assigned_user_id=user.id), user
        )
        task = create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Future task",
                due_date=date(2030, 6, 1),
                assigned_user_id=user.id,
            ),
            user,
        )
        creation_day = date.today()

        board_by_due = get_work_board(db, start_date=date(2030, 6, 1), end_date=date(2030, 6, 1), current_user=user)
        assert len(board_by_due) == 1

        update_preferences(db, user, WorkBoardPreferencesUpdateRequest(task_date_field="created_at"))
        board_by_created = get_work_board(
            db, start_date=creation_day, end_date=creation_day, current_user=user
        )
        assert any(i.id == task.id for i in board_by_created)
