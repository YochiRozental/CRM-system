import pytest

from app.core.security import hash_password
from app.models.user import User
from app.services.auth_service import (
    AuthenticationError,
    authenticate_user,
    issue_tokens,
    refresh_access_token,
)


def make_user(db, *, email="test@example.com", password="Sup3rSecret!", is_active=True) -> User:
    user = User(
        name="Test User",
        email_raw=email,
        email_normalized=email.lower(),
        password_hash=hash_password(password),
        is_active=is_active,
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


class TestAuthenticateUser:
    def test_correct_credentials_succeed(self, db):
        make_user(db, email="user@example.com", password="correct-horse")
        user = authenticate_user(db, email="user@example.com", password="correct-horse")
        assert user.email_normalized == "user@example.com"

    def test_wrong_password_raises(self, db):
        make_user(db, email="user@example.com", password="correct-horse")
        with pytest.raises(AuthenticationError):
            authenticate_user(db, email="user@example.com", password="wrong")

    def test_unknown_email_raises(self, db):
        with pytest.raises(AuthenticationError):
            authenticate_user(db, email="nobody@example.com", password="whatever")

    def test_inactive_user_cannot_login(self, db):
        make_user(db, email="inactive@example.com", password="pw", is_active=False)
        with pytest.raises(AuthenticationError):
            authenticate_user(db, email="inactive@example.com", password="pw")

    def test_email_matching_is_case_insensitive(self, db):
        make_user(db, email="user@example.com", password="pw")
        user = authenticate_user(db, email="USER@EXAMPLE.COM", password="pw")
        assert user.email_normalized == "user@example.com"


class TestTokenLifecycle:
    def test_issue_and_refresh_tokens(self, db):
        user = make_user(db)
        tokens = issue_tokens(user)
        assert tokens.access_token
        assert tokens.refresh_token
        assert tokens.access_token != tokens.refresh_token

        new_tokens = refresh_access_token(db, refresh_token=tokens.refresh_token)
        assert new_tokens.access_token
        assert new_tokens.refresh_token

    def test_access_token_rejected_as_refresh_token(self, db):
        user = make_user(db)
        tokens = issue_tokens(user)
        with pytest.raises(AuthenticationError):
            refresh_access_token(db, refresh_token=tokens.access_token)
