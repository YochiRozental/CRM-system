"""Import every model here so that `Base.metadata` (used by Alembic
autogenerate and by tests that create tables directly) always sees the
full schema, regardless of which module happens to be imported first."""
from app.models.audit import AuditEvent
from app.models.lead import Campaign, Lead
from app.models.lead_message import LeadMessage
from app.models.meeting import Meeting
from app.models.project import Project
from app.models.party import (
    CustomerProfile,
    Organization,
    Party,
    PartyRelationship,
    PartyRole,
    Person,
)
from app.models.payment import Payment
from app.models.property import PartyPropertyLink, ProjectPropertyLink, Property
from app.models.task_template import TaskTemplate, TaskTemplateItem
from app.models.timeline import Task, TimelineEvent
from app.models.user import Permission, Role, RolePermission, User
from app.models.work_board_preference import WorkBoardPreference

__all__ = [
    "AuditEvent",
    "Campaign",
    "Lead",
    "LeadMessage",
    "Meeting",
    "Project",
    "CustomerProfile",
    "Organization",
    "Party",
    "PartyRelationship",
    "PartyRole",
    "Person",
    "PartyPropertyLink",
    "Payment",
    "ProjectPropertyLink",
    "Property",
    "TaskTemplate",
    "TaskTemplateItem",
    "Task",
    "TimelineEvent",
    "Permission",
    "Role",
    "RolePermission",
    "User",
    "WorkBoardPreference",
]
