"""Test configuration.

Tests run against a dedicated PostgreSQL database (arion_test) that has
already had the real Alembic migrations applied - this is deliberate: we
want tests to exercise the actual triggers, check constraints, and partial
unique indexes created by the migrations, not a re-synthesized schema.

Isolation strategy: each test gets a session bound to a fresh connection;
after the test, every business table is TRUNCATEd with CASCADE so the next
test starts from a clean slate regardless of FK direction.
"""
import os

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://arion:arion_dev_password@localhost:5432/arion_test",
)

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

TABLES_IN_TRUNCATE_ORDER = [
    "audit_events",
    "work_board_preferences",
    "meetings",
    "task_template_items",
    "task_templates",
    "tasks",
    "timeline_events",
    "lead_messages",
    "payments",
    "projects",
    "party_relationships",
    "party_property_links",
    "project_property_links",
    "party_roles",
    "customer_profiles",
    "leads",
    "campaigns",
    "organizations",
    "persons",
    "parties",
    "properties",
    "role_permissions",
    "permissions",
    "roles",
    "users",
]


@pytest.fixture(scope="session")
def engine():
    settings = get_settings()
    assert "arion_test" in settings.database_url, (
        "Refusing to run tests against a non-test database: "
        f"{settings.database_url}"
    )
    return create_engine(settings.database_url, future=True)


@pytest.fixture()
def db(engine) -> Session:
    session_factory = sessionmaker(bind=engine, future=True)
    session = session_factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        with engine.begin() as conn:
            conn.execute(
                text(f"TRUNCATE TABLE {', '.join(TABLES_IN_TRUNCATE_ORDER)} CASCADE")
            )
