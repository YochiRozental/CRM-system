"""Central, single source of truth for all business enums.

Per project convention: every business-meaningful enum is defined here and
imported elsewhere - never redefined ad hoc next to a model.
"""
import enum


class PartyType(str, enum.Enum):
    PERSON = "person"
    ORGANIZATION = "organization"


class PartyRoleType(str, enum.Enum):
    PROSPECT = "prospect"
    CUSTOMER = "customer"
    SUPPLIER = "supplier"
    CONSULTANT = "consultant"
    CONTRACTOR = "contractor"
    AUTHORITY_CONTACT = "authority_contact"


class PartyRoleStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class LeadStatus(str, enum.Enum):
    NEW = "new"
    AWAITING_QUESTIONNAIRE = "awaiting_questionnaire"
    AWAITING_REVIEW = "awaiting_review"
    IN_PROGRESS = "in_progress"
    MEETING_SCHEDULED = "meeting_scheduled"
    NOT_RELEVANT = "not_relevant"
    POTENTIAL = "potential"
    PROPOSAL_SENT = "proposal_sent"
    AWAITING_DECISION = "awaiting_decision"
    SIGNED = "signed"
    REJECTED = "rejected"


class PropertyRelationType(str, enum.Enum):
    OWNER = "owner"
    LEASEHOLDER = "leaseholder"
    TENANT = "tenant"
    ORDERER = "orderer"
    PAYER = "payer"
    DEVELOPER = "developer"
    ORG_REPRESENTATIVE = "org_representative"
    PROJECT_MANAGER = "project_manager"
    LAWYER = "lawyer"
    APPROVING_AUTHORITY = "approving_authority"
    USER_OF_PROPERTY = "user_of_property"


class ProjectStatus(str, enum.Enum):
    PLANNING = "planning"
    ACTIVE = "active"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class PrimaryContextType(str, enum.Enum):
    PARTY = "party"
    LEAD = "lead"
    PROPERTY = "property"
    PROJECT = "project"  # reserved for MOD-003, not yet used


class PaymentStatus(str, enum.Enum):
    OPEN = "open"
    PAID = "paid"


class TaskDateField(str, enum.Enum):
    DUE_DATE = "due_date"
    CREATED_AT = "created_at"


class LeadDateField(str, enum.Enum):
    REMINDER_DATE = "reminder_date"
    CREATED_AT = "created_at"


class ActorType(str, enum.Enum):
    USER = "user"
    AI_AGENT = "ai_agent"
    SYSTEM_AUTOMATION = "system_automation"
    INTEGRATION = "integration"
    SCHEDULED_JOB = "scheduled_job"


class AuditAction(str, enum.Enum):
    CREATE = "create"
    UPDATE = "update"
    ARCHIVE = "archive"
    RESTORE = "restore"
    ARCHIVE_BLOCKED = "archive_blocked"
    LOGIN = "login"
    LOGIN_FAILED = "login_failed"
    TOKEN_REFRESH = "token_refresh"
