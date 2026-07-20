from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import get_current_user
from app.permissions.service import user_can_view_all
from app.schemas.auth import LoginRequest, RefreshRequest, TokenPair, UserRead
from app.services.auth_service import (
    AuthenticationError,
    authenticate_user,
    issue_tokens,
    refresh_access_token,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenPair:
    try:
        user = authenticate_user(db, email=payload.email, password=payload.password)
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)
        ) from exc
    return issue_tokens(user)


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenPair:
    try:
        return refresh_access_token(db, refresh_token=payload.refresh_token)
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)
        ) from exc


@router.get("/me", response_model=UserRead)
def me(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> UserRead:
    return UserRead(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email_raw,
        is_active=current_user.is_active,
        role_name=current_user.role.name if current_user.role else None,
        can_manage_users=user_can_view_all(db, user=current_user),
    )
