"""Authentication business logic. The API layer never touches the ORM or
password hashing directly - it only calls into this service."""
import uuid

from sqlalchemy.orm import Session

from app.core.security import (
    InvalidTokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenPair
from app.utils.enums import ActorType, AuditAction
from app.utils.normalization import normalize_email
from app.audit.service import record_event


class AuthenticationError(Exception):
    pass


def authenticate_user(db: Session, *, email: str, password: str) -> User:
    repo = UserRepository(db)
    email_normalized = normalize_email(email)
    user = repo.get_by_email_normalized(email_normalized)

    if user is None or user.archived_at is not None or not user.is_active:
        record_event(
            db,
            entity_type="user",
            entity_id=None,
            action=AuditAction.LOGIN_FAILED,
            actor_type=ActorType.USER,
            actor_ref=email_normalized,
            actor_display_name=email_normalized,
            extra_data={"reason": "user_not_found_or_inactive"},
        )
        db.commit()
        raise AuthenticationError("Invalid email or password")

    if not verify_password(password, user.password_hash):
        record_event(
            db,
            entity_type="user",
            entity_id=user.id,
            action=AuditAction.LOGIN_FAILED,
            actor_type=ActorType.USER,
            actor_ref=str(user.id),
            actor_display_name=user.name,
            extra_data={"reason": "bad_password"},
        )
        db.commit()
        raise AuthenticationError("Invalid email or password")

    record_event(
        db,
        entity_type="user",
        entity_id=user.id,
        action=AuditAction.LOGIN,
        actor_type=ActorType.USER,
        actor_ref=str(user.id),
        actor_display_name=user.name,
    )
    db.commit()
    return user


def issue_tokens(user: User) -> TokenPair:
    return TokenPair(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


def refresh_access_token(db: Session, *, refresh_token: str) -> TokenPair:
    try:
        user_id = decode_token(refresh_token, expected_type="refresh")
    except InvalidTokenError as exc:
        raise AuthenticationError(str(exc)) from exc

    repo = UserRepository(db)
    user = repo.get(user_id)
    if user is None or user.archived_at is not None or not user.is_active:
        raise AuthenticationError("User no longer active")

    record_event(
        db,
        entity_type="user",
        entity_id=user.id,
        action=AuditAction.TOKEN_REFRESH,
        actor_type=ActorType.USER,
        actor_ref=str(user.id),
        actor_display_name=user.name,
    )
    db.commit()

    return TokenPair(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


def get_user_from_access_token(db: Session, *, access_token: str) -> User:
    try:
        user_id: uuid.UUID = decode_token(access_token, expected_type="access")
    except InvalidTokenError as exc:
        raise AuthenticationError(str(exc)) from exc

    repo = UserRepository(db)
    user = repo.get(user_id)
    if user is None or user.archived_at is not None or not user.is_active:
        raise AuthenticationError("User no longer active")
    return user
