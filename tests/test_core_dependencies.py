"""Tests for core dependencies."""

import pytest
from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from jose import jwt

from app.core.config import settings
from app.core.dependencies import get_current_user, get_optional_user
from app.core.security import create_access_token


class TestGetCurrentUser:
    """Test get_current_user dependency."""

    @pytest.mark.asyncio
    async def test_get_current_user_success(self, db_session, test_user):
        """Test successful user retrieval."""
        if test_user.id is None:
            pytest.skip("Test user has no ID")
        token = create_access_token({"sub": test_user.id})
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

        user = await get_current_user(credentials, db_session)
        assert user.id == test_user.id
        assert user.email == test_user.email

    @pytest.mark.asyncio
    async def test_get_current_user_missing_credentials(self, db_session):
        """Test get_current_user with missing credentials."""
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="")

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_current_user_empty_token(self, db_session):
        """Test get_current_user with empty token."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="   ",  # Whitespace only
        )

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self, db_session):
        """Test get_current_user with invalid token."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer", credentials="invalid.token.here"
        )

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_current_user_wrong_token_type(self, db_session, test_user):
        """Test get_current_user with refresh token instead of access token."""
        from app.core.security import create_refresh_token

        if test_user.id is None:
            pytest.skip("Test user has no ID")
        token = create_refresh_token({"sub": test_user.id})
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_current_user_missing_user_id(self, db_session):
        """Test get_current_user with token missing user_id."""
        token = jwt.encode({"type": "access"}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_current_user_invalid_user_id(self, db_session):
        """Test get_current_user with invalid user_id in token."""
        token = jwt.encode(
            {"sub": "invalid", "type": "access"}, settings.SECRET_KEY, algorithm=settings.ALGORITHM
        )
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_current_user_negative_user_id(self, db_session):
        """Test get_current_user with negative user_id."""
        token = jwt.encode(
            {"sub": -1, "type": "access"}, settings.SECRET_KEY, algorithm=settings.ALGORITHM
        )
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_current_user_nonexistent_user(self, db_session):
        """Test get_current_user with non-existent user."""
        token = create_access_token({"sub": 99999})
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_current_user_inactive(self, db_session, inactive_user):
        """Test get_current_user with inactive user."""
        if inactive_user.id is None:
            pytest.skip("Inactive user has no ID")
        token = create_access_token({"sub": inactive_user.id})
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

        with pytest.raises(HTTPException) as exc:
            await get_current_user(credentials, db_session)
        assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED


class TestGetOptionalUser:
    """Test get_optional_user dependency."""

    @pytest.mark.asyncio
    async def test_get_optional_user_no_credentials(self, db_session):
        """Test get_optional_user with no credentials."""
        user = await get_optional_user(None, db_session)
        assert user is None

    @pytest.mark.asyncio
    async def test_get_optional_user_valid_token(self, db_session, test_user):
        """Test get_optional_user with valid token."""
        if test_user.id is None:
            pytest.skip("Test user has no ID")
        token = create_access_token({"sub": test_user.id})
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

        user = await get_optional_user(credentials, db_session)
        assert user is not None
        assert user.id == test_user.id

    @pytest.mark.asyncio
    async def test_get_optional_user_invalid_token(self, db_session):
        """Test get_optional_user with invalid token."""
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="invalid.token")

        user = await get_optional_user(credentials, db_session)
        assert user is None
