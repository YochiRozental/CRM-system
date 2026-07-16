import pytest
from pydantic import ValidationError

from app.core.security import hash_password
from app.models.user import User
from app.schemas.lead import LeadCreateRequest
from app.schemas.party import PersonInput
from app.schemas.project import ProjectCreateRequest
from app.schemas.task import TaskCreateRequest
from app.schemas.timeline import NoteCreateRequest
from app.services.lead_service import convert_lead_to_customer, create_lead
from app.services.project_service import (
    ProjectNotFoundError,
    create_project,
    get_project,
    list_projects,
    update_project_status,
)
from app.services.task_service import TaskNotFoundError, create_task, list_tasks, update_task_status
from app.services.timeline_service import create_note, list_timeline_for_context
from app.utils.enums import PrimaryContextType, ProjectStatus, TaskStatus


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


def make_customer_party(db, user):
    created = create_lead(
        db,
        LeadCreateRequest(person=PersonInput(first_name="Gil", last_name="Barak"), source="referral"),
        user,
    )
    convert_lead_to_customer(db, created.lead.id, user)
    return created.lead.party_id


class TestProjectService:
    def test_create_and_get_project(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)
        project = create_project(
            db, ProjectCreateRequest(party_id=party_id, name="Renovation"), user
        )
        assert project.status == ProjectStatus.PLANNING
        assert project.party.id == party_id

        fetched = get_project(db, project.id)
        assert fetched.name == "Renovation"

    def test_get_missing_project_raises(self, db):
        import uuid

        with pytest.raises(ProjectNotFoundError):
            get_project(db, uuid.uuid4())

    def test_list_projects_filters_by_party(self, db):
        user = make_user(db)
        party_a = make_customer_party(db, user)
        create_project(db, ProjectCreateRequest(party_id=party_a, name="Project A"), user)

        all_projects = list_projects(db)
        assert len(all_projects) == 1
        filtered = list_projects(db, party_id=party_a)
        assert len(filtered) == 1

    def test_update_status_writes_timeline_event(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)
        project = create_project(db, ProjectCreateRequest(party_id=party_id, name="Renovation"), user)

        updated = update_project_status(db, project.id, ProjectStatus.ACTIVE, user, reason="kickoff")
        assert updated.status == ProjectStatus.ACTIVE

        events = list_timeline_for_context(db, project_id=project.id)
        event_types = [e.event_type for e in events]
        assert "project_created" in event_types
        assert "status_change" in event_types


class TestTaskService:
    def test_create_task_requires_at_least_one_context(self):
        with pytest.raises(ValidationError):
            TaskCreateRequest(primary_context_type=PrimaryContextType.PARTY, title="No context")

    def test_create_and_list_task_for_project(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)
        project = create_project(db, ProjectCreateRequest(party_id=party_id, name="Renovation"), user)

        task = create_task(
            db,
            TaskCreateRequest(
                party_id=party_id,
                project_id=project.id,
                primary_context_type=PrimaryContextType.PROJECT,
                title="Schedule contractor meeting",
            ),
            user,
        )
        assert task.status == TaskStatus.OPEN

        tasks_for_project = list_tasks(db, project_id=project.id)
        assert len(tasks_for_project) == 1
        tasks_for_party = list_tasks(db, party_id=party_id)
        assert len(tasks_for_party) == 1

    def test_update_task_status(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)
        task = create_task(
            db,
            TaskCreateRequest(
                party_id=party_id, primary_context_type=PrimaryContextType.PARTY, title="Call back"
            ),
            user,
        )
        updated = update_task_status(db, task.id, TaskStatus.DONE, user)
        assert updated.status == TaskStatus.DONE

    def test_update_missing_task_raises(self, db):
        import uuid

        user = make_user(db)
        with pytest.raises(TaskNotFoundError):
            update_task_status(db, uuid.uuid4(), TaskStatus.DONE, user)


class TestTimelineNotes:
    def test_create_note_requires_context(self):
        with pytest.raises(ValidationError):
            NoteCreateRequest(primary_context_type=PrimaryContextType.PARTY, text="orphan note")

    def test_create_and_list_note(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)
        note = create_note(
            db,
            NoteCreateRequest(
                party_id=party_id, primary_context_type=PrimaryContextType.PARTY, text="Called client"
            ),
            user,
        )
        assert note.event_type == "note"

        events = list_timeline_for_context(db, party_id=party_id)
        assert any(e.event_type == "note" and e.description == "Called client" for e in events)
