"""Tests for custom exceptions."""

import pytest
from fastapi import status

from app.core.exceptions import ConflictError, NotFoundError


class TestNotFoundError:
    """Test NotFoundError exception."""

    def test_not_found_error_default(self):
        """Test NotFoundError with default message."""
        error = NotFoundError()
        assert error.status_code == status.HTTP_404_NOT_FOUND
        assert "Resource not found" in error.detail

    def test_not_found_error_custom(self):
        """Test NotFoundError with custom resource name."""
        error = NotFoundError("User")
        assert error.status_code == status.HTTP_404_NOT_FOUND
        assert error.detail == "User not found"

    def test_not_found_error_raises(self):
        """Test NotFoundError can be raised."""
        with pytest.raises(NotFoundError) as exc:
            raise NotFoundError("Lead")
        assert exc.value.status_code == status.HTTP_404_NOT_FOUND
        assert exc.value.detail == "Lead not found"


class TestConflictError:
    """Test ConflictError exception."""

    def test_conflict_error_default(self):
        """Test ConflictError with default message."""
        error = ConflictError("Duplicate email")
        assert error.status_code == status.HTTP_400_BAD_REQUEST
        assert error.detail == "Duplicate email"

    def test_conflict_error_custom(self):
        """Test ConflictError with custom detail."""
        error = ConflictError("Slug already exists")
        assert error.status_code == status.HTTP_400_BAD_REQUEST
        assert error.detail == "Slug already exists"

    def test_conflict_error_raises(self):
        """Test ConflictError can be raised."""
        with pytest.raises(ConflictError) as exc:
            raise ConflictError("Email already registered")
        assert exc.value.status_code == status.HTTP_400_BAD_REQUEST
        assert exc.value.detail == "Email already registered"
