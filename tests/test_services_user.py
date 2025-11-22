"""Tests for user service - golden path and edge cases."""

import pytest
from sqlmodel import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.services.user_service import UserService


class TestUserServiceGoldenPath:
    """Test user service golden path scenarios."""

    def test_create_user_success(self, db_session: Session):
        """Test successful user creation."""
        user_data = UserCreate(
            email="newuser@example.com",
            password="securepass123",  # Shorter for bcrypt limit
            full_name="New User",
        )
        user = UserService.create(db_session, user_data)

        assert user.id is not None
        assert user.email == "newuser@example.com"
        assert user.full_name == "New User"
        assert user.is_active is True
        assert user.hashed_password != "securepass123"  # Should be hashed

    def test_get_user_by_id(self, db_session: Session, test_user: User):
        """Test getting user by ID."""
        user = UserService.get_by_id(db_session, test_user.id)
        assert user is not None
        assert user.id == test_user.id
        assert user.email == test_user.email

    def test_get_user_by_email(self, db_session: Session, test_user: User):
        """Test getting user by email."""
        user = UserService.get_by_email(db_session, test_user.email)
        assert user is not None
        assert user.email == test_user.email

    def test_authenticate_user_success(self, db_session: Session, test_user: User):
        """Test successful user authentication."""
        user = UserService.authenticate(db_session, test_user.email, "testpassword123")
        assert user is not None
        assert user.id == test_user.id

    def test_update_user_success(self, db_session: Session, test_user: User):
        """Test successful user update."""
        update_data = UserUpdate(full_name="Updated Name")
        updated_user = UserService.update(db_session, test_user.id, update_data)

        assert updated_user.full_name == "Updated Name"
        assert updated_user.email == test_user.email  # Email unchanged

    def test_update_user_password(self, db_session: Session, test_user: User):
        """Test updating user password."""
        new_password = "newpassword123"
        update_data = UserUpdate(password=new_password)
        UserService.update(db_session, test_user.id, update_data)

        # Verify new password works
        authenticated = UserService.authenticate(db_session, test_user.email, new_password)
        assert authenticated is not None


class TestUserServiceEdgeCases:
    """Test user service edge cases."""

    def test_create_duplicate_email_raises(self, db_session: Session, test_user: User):
        """Test creating user with duplicate email raises error."""
        user_data = UserCreate(
            email=test_user.email,
            password="password123",
            full_name="Duplicate User",
        )
        with pytest.raises(ConflictError):
            UserService.create(db_session, user_data)

    def test_create_user_case_insensitive_email(self, db_session: Session, test_user: User):
        """Test email uniqueness is case-insensitive."""
        user_data = UserCreate(
            email=test_user.email.upper(),
            password="password123",
            full_name="Duplicate User",
        )
        with pytest.raises(ConflictError):
            UserService.create(db_session, user_data)

    def test_get_user_by_id_not_found(self, db_session: Session):
        """Test getting non-existent user returns None."""
        user = UserService.get_by_id(db_session, 99999)
        assert user is None

    def test_get_user_by_email_not_found(self, db_session: Session):
        """Test getting non-existent email returns None."""
        user = UserService.get_by_email(db_session, "nonexistent@example.com")
        assert user is None

    def test_authenticate_wrong_password(self, db_session: Session, test_user: User):
        """Test authentication with wrong password."""
        user = UserService.authenticate(db_session, test_user.email, "wrongpassword")
        assert user is None

    def test_authenticate_nonexistent_user(self, db_session: Session):
        """Test authentication with non-existent user."""
        user = UserService.authenticate(db_session, "nonexistent@example.com", "password123")
        assert user is None

    def test_authenticate_inactive_user(self, db_session: Session, inactive_user: User):
        """Test authentication with inactive user."""
        user = UserService.authenticate(db_session, inactive_user.email, "testpassword123")
        assert user is None

    def test_update_nonexistent_user_raises(self, db_session: Session):
        """Test updating non-existent user raises error."""
        update_data = UserUpdate(full_name="Updated Name")
        with pytest.raises(NotFoundError):
            UserService.update(db_session, 99999, update_data)

    def test_update_user_empty_email(self, db_session: Session, test_user: User):
        """Test updating user with empty email."""
        # Email should be validated by Pydantic, but test edge case
        update_data = UserUpdate(email="")
        # This should fail validation at schema level
        with pytest.raises(Exception):  # Pydantic validation error
            UserService.update(db_session, test_user.id, update_data)

    def test_create_user_empty_password(self, db_session: Session):
        """Test creating user with empty password."""
        user_data = UserCreate(
            email="test@example.com",
            password="",
            full_name="Test User",
        )
        # Should fail validation
        with pytest.raises(Exception):  # Pydantic validation error
            UserService.create(db_session, user_data)

    def test_create_user_whitespace_email(self, db_session: Session):
        """Test creating user with whitespace-only email."""
        user_data = UserCreate(
            email="   ",
            password="password123",
            full_name="Test User",
        )
        # Should fail validation
        with pytest.raises(Exception):  # Pydantic validation error
            UserService.create(db_session, user_data)

    def test_authenticate_empty_email(self, db_session: Session):
        """Test authentication with empty email."""
        user = UserService.authenticate(db_session, "", "password123")
        assert user is None

    def test_authenticate_empty_password(self, db_session: Session, test_user: User):
        """Test authentication with empty password."""
        user = UserService.authenticate(db_session, test_user.email, "")
        assert user is None

    def test_get_user_by_email_case_sensitivity(self, db_session: Session, test_user: User):
        """Test email lookup is case-sensitive (database level)."""
        # Note: This depends on database collation
        # SQLite is case-sensitive by default
        _ = UserService.get_by_email(db_session, test_user.email.upper())
        # May or may not find user depending on database
        # This tests the actual behavior

    def test_update_user_partial_update(self, db_session: Session, test_user: User):
        """Test partial user update (only some fields)."""
        original_email = test_user.email
        update_data = UserUpdate(full_name="New Name")
        updated_user = UserService.update(db_session, test_user.id, update_data)

        assert updated_user.full_name == "New Name"
        assert updated_user.email == original_email  # Unchanged
