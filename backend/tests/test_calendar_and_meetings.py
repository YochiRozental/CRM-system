from datetime import date, datetime, timezone

import pytest

from app.core.security import hash_password
from app.models.user import Permission, Role, RolePermission, User
from app.schemas.lead import LeadCreateRequest
from app.schemas.meeting import MeetingCreateRequest, MeetingUpdateRequest
from app.schemas.party import PersonInput
from app.schemas.task import TaskCreateRequest
from app.services.calendar_service import get_work_board
from app.services.lead_service import create_lead
from app.services.meeting_service import MeetingNotFoundError, create_meeting, list_meetings, update_meeting
from app.services.task_service import create_task
from app.utils.enums import PrimaryContextType


def make_manager(db) -> User:
    role = Role(name="manager-role")
    db.add(role)
    db.flush()
    perm = Permission(resource="users", action="manage")
    db.add(perm)
    db.flush()
    db.add(RolePermission(role_id=role.id, permission_id=perm.id))
    db.flush()
    user = User(
        name="Manager",
        email_raw="manager@example.com",
        email_normalized="manager@example.com",
        password_hash=hash_password("pw"),
        role_id=role.id,
    )
    db.add(user)
    db.commit()
    return user


def make_employee(db, name="Employee") -> User:
    user = User(
        name=name,
        email_raw=f"{name.lower()}@example.com",
        email_normalized=f"{name.lower()}@example.com",
        password_hash=hash_password("pw"),
    )
    db.add(user)
    db.commit()
    return user


class TestMeetingService:
    def test_create_meeting_defaults_to_current_user(self, db):
        manager = make_manager(db)
        meeting = create_meeting(
            db,
            MeetingCreateRequest(title="Sync", start_time=datetime(2026, 7, 16, 10, 0, tzinfo=timezone.utc)),
            manager,
        )
        assert meeting.assigned_user_id == manager.id
        assert meeting.assigned_user_name == "Manager"

    def test_create_meeting_with_explicit_assignee(self, db):
        manager = make_manager(db)
        employee = make_employee(db)
        meeting = create_meeting(
            db,
            MeetingCreateRequest(
                title="Client call",
                start_time=datetime(2026, 7, 16, 10, 0, tzinfo=timezone.utc),
                assigned_user_id=employee.id,
            ),
            manager,
        )
        assert meeting.assigned_user_id == employee.id

    def test_list_meetings_in_range(self, db):
        manager = make_manager(db)
        create_meeting(
            db, MeetingCreateRequest(title="In range", start_time=datetime(2026, 7, 16, 9, 0, tzinfo=timezone.utc)), manager
        )
        create_meeting(
            db, MeetingCreateRequest(title="Out of range", start_time=datetime(2026, 8, 1, 9, 0, tzinfo=timezone.utc)), manager
        )
        results = list_meetings(
            db,
            start=datetime(2026, 7, 16, 0, 0, tzinfo=timezone.utc),
            end=datetime(2026, 7, 16, 23, 59, tzinfo=timezone.utc),
            current_user=manager,
        )
        assert len(results) == 1
        assert results[0].title == "In range"

    def test_employee_only_sees_own_meetings(self, db):
        manager = make_manager(db)
        employee = make_employee(db)
        create_meeting(
            db,
            MeetingCreateRequest(
                title="Manager's meeting", start_time=datetime(2026, 7, 16, 9, 0, tzinfo=timezone.utc)
            ),
            manager,
        )
        create_meeting(
            db,
            MeetingCreateRequest(
                title="Employee's meeting",
                start_time=datetime(2026, 7, 16, 11, 0, tzinfo=timezone.utc),
                assigned_user_id=employee.id,
            ),
            manager,
        )

        all_meetings = list_meetings(
            db,
            start=datetime(2026, 7, 16, 0, 0, tzinfo=timezone.utc),
            end=datetime(2026, 7, 16, 23, 59, tzinfo=timezone.utc),
            current_user=manager,
        )
        assert len(all_meetings) == 2

        own_meetings = list_meetings(
            db,
            start=datetime(2026, 7, 16, 0, 0, tzinfo=timezone.utc),
            end=datetime(2026, 7, 16, 23, 59, tzinfo=timezone.utc),
            current_user=employee,
        )
        assert len(own_meetings) == 1
        assert own_meetings[0].title == "Employee's meeting"

    def test_update_meeting(self, db):
        manager = make_manager(db)
        meeting = create_meeting(
            db, MeetingCreateRequest(title="Sync", start_time=datetime(2026, 7, 16, 9, 0, tzinfo=timezone.utc)), manager
        )
        updated = update_meeting(db, meeting.id, MeetingUpdateRequest(location="Zoom"), manager)
        assert updated.location == "Zoom"

    def test_update_missing_meeting_raises(self, db):
        import uuid

        manager = make_manager(db)
        with pytest.raises(MeetingNotFoundError):
            update_meeting(db, uuid.uuid4(), MeetingUpdateRequest(title="x"), manager)


class TestWorkBoard:
    def test_work_board_merges_tasks_and_meetings(self, db):
        manager = make_manager(db)
        created = create_lead(
            db, LeadCreateRequest(person=PersonInput(first_name="A", last_name="A"), source="x"), manager
        )
        create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Due today",
                due_date=date(2026, 7, 16),
            ),
            manager,
        )
        create_meeting(
            db,
            MeetingCreateRequest(title="Meeting today", start_time=datetime(2026, 7, 16, 14, 0, tzinfo=timezone.utc)),
            manager,
        )

        board = get_work_board(db, start_date=date(2026, 7, 16), end_date=date(2026, 7, 16), current_user=manager)
        types = sorted(i.item_type for i in board)
        assert types == ["meeting", "task"]

    def test_work_board_scoped_for_employee(self, db):
        manager = make_manager(db)
        employee = make_employee(db)
        created = create_lead(
            db, LeadCreateRequest(person=PersonInput(first_name="A", last_name="A"), source="x"), manager
        )
        create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Manager's task",
                due_date=date(2026, 7, 16),
            ),
            manager,
        )
        create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Employee's task",
                due_date=date(2026, 7, 16),
                assigned_user_id=employee.id,
            ),
            manager,
        )

        board = get_work_board(db, start_date=date(2026, 7, 16), end_date=date(2026, 7, 16), current_user=employee)
        assert len(board) == 1
        assert board[0].title == "Employee's task"
