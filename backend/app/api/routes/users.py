from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import get_current_user, require_permission
from app.schemas.user import RoleListItem, UserCreateRequest, UserFullRead, UserListItem
from app.services.user_service import (
    DuplicateEmailError,
    RoleNotFoundError,
    create_user,
    list_all_users,
    list_roles,
)

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("", response_model=list[UserListItem])
def list_users_endpoint(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> list[UserListItem]:
    """Any authenticated user can see the (active, non-archived) user list -
    this is only used to populate assignee / account-manager dropdowns,
    not to expose sensitive account data."""
    stmt = select(User).where(User.is_active.is_(True), User.archived_at.is_(None))
    users = list(db.execute(stmt).scalars().all())
    return [UserListItem.model_validate(u) for u in users]


@router.post("", response_model=UserFullRead)
def create_user_endpoint(
    payload: UserCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("users", "manage")),
) -> UserFullRead:
    try:
        return create_user(db, payload, current_user)
    except DuplicateEmailError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except RoleNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get(
    "/full",
    response_model=list[UserFullRead],
    dependencies=[Depends(require_permission("users", "manage"))],
)
def list_users_full_endpoint(db: Session = Depends(get_db)) -> list[UserFullRead]:
    """Manager-only: full user list including role assignment, for the
    user-management screen."""
    return list_all_users(db)


@router.get(
    "/roles",
    response_model=list[RoleListItem],
    dependencies=[Depends(require_permission("users", "manage"))],
)
def list_roles_endpoint(db: Session = Depends(get_db)) -> list[RoleListItem]:
    return list_roles(db)
