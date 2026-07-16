import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit.service import record_event
from app.core.security import hash_password
from app.models.user import Role, User
from app.repositories.role_repository import RoleRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import RoleListItem, UserCreateRequest, UserFullRead
from app.utils.enums import ActorType, AuditAction
from app.utils.normalization import normalize_email


class UserServiceError(Exception):
    pass


class DuplicateEmailError(UserServiceError):
    pass


class RoleNotFoundError(UserServiceError):
    pass


def create_user(db: Session, request: UserCreateRequest, current_user: User) -> UserFullRead:
    email_normalized = normalize_email(request.email)

    user_repo = UserRepository(db)
    if user_repo.get_by_email_normalized(email_normalized) is not None:
        raise DuplicateEmailError(f"A user with email {request.email} already exists")

    role_id = None
    if request.role_name:
        role_repo = RoleRepository(db)
        role = role_repo.get_by_name(request.role_name)
        if role is None:
            raise RoleNotFoundError(f"Role '{request.role_name}' does not exist")
        role_id = role.id

    new_user = User(
        name=request.name,
        email_raw=request.email,
        email_normalized=email_normalized,
        password_hash=hash_password(request.password),
        is_active=True,
        role_id=role_id,
    )
    db.add(new_user)
    db.flush()

    record_event(
        db,
        entity_type="user",
        entity_id=new_user.id,
        action=AuditAction.CREATE,
        actor_type=ActorType.USER,
        actor_ref=str(current_user.id),
        actor_display_name=current_user.name,
        extra_data={"created_email": email_normalized, "role_name": request.role_name},
    )
    db.commit()
    return _to_user_full_read(db, new_user)


def list_all_users(db: Session) -> list[UserFullRead]:
    stmt = select(User).where(User.archived_at.is_(None))
    users = list(db.execute(stmt).scalars().all())
    return [_to_user_full_read(db, u) for u in users]


def list_roles(db: Session) -> list[RoleListItem]:
    stmt = select(Role)
    roles = list(db.execute(stmt).scalars().all())
    return [RoleListItem.model_validate(r) for r in roles]


def _to_user_full_read(db: Session, user: User) -> UserFullRead:
    role = db.get(Role, user.role_id) if user.role_id else None
    return UserFullRead(
        id=user.id,
        name=user.name,
        email=user.email_raw,
        is_active=user.is_active,
        role_id=user.role_id,
        role_name=role.name if role else None,
    )
