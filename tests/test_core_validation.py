"""Tests for core validation utilities."""

import pytest
from fastapi import HTTPException

from app.core.validation import (
    validate_date_range,
    validate_email,
    validate_id,
    validate_pagination,
    validate_password,
    validate_phone,
    validate_slug,
    validate_status,
    validate_string,
)


class TestValidateString:
    """Test string validation."""

    def test_valid_string(self):
        """Test valid string passes."""
        result = validate_string("hello", "field")
        assert result == "hello"

    def test_empty_string_raises(self):
        """Test empty string raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_string("", "field")
        assert exc.value.status_code == 400

    def test_whitespace_only_raises(self):
        """Test whitespace-only string raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_string("   ", "field")
        assert exc.value.status_code == 400

    def test_too_long_raises(self):
        """Test string exceeding max length raises error."""
        long_string = "a" * 1001
        with pytest.raises(HTTPException) as exc:
            validate_string(long_string, "field", max_length=1000)
        assert exc.value.status_code == 400

    def test_too_short_raises(self):
        """Test string below min length raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_string("ab", "field", min_length=5)
        assert exc.value.status_code == 400

    def test_none_with_allow_empty(self):
        """Test None with allow_empty returns None."""
        result = validate_string(None, "field", allow_empty=True)
        assert result is None

    def test_strips_whitespace(self):
        """Test whitespace is stripped."""
        result = validate_string("  hello  ", "field")
        assert result == "hello"


class TestValidateEmail:
    """Test email validation."""

    def test_valid_email(self):
        """Test valid email passes."""
        result = validate_email("test@example.com", "Email")
        assert result == "test@example.com"

    def test_invalid_format_raises(self):
        """Test invalid email format raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_email("invalid-email", "Email")
        assert exc.value.status_code == 400

    def test_empty_email_with_allow_empty(self):
        """Test empty email with allow_empty returns None."""
        result = validate_email("", "Email", allow_empty=True)
        assert result is None

    def test_too_long_email_raises(self):
        """Test email exceeding max length raises error."""
        long_email = "a" * 250 + "@example.com"
        with pytest.raises(HTTPException) as exc:
            validate_email(long_email, "Email")
        assert exc.value.status_code == 400

    def test_normalizes_to_lowercase(self):
        """Test email is normalized to lowercase."""
        result = validate_email("Test@Example.COM", "Email")
        assert result == "test@example.com"


class TestValidatePhone:
    """Test phone validation."""

    def test_valid_phone(self):
        """Test valid phone passes."""
        result = validate_phone("1234567890", "Phone")
        assert result == "1234567890"

    def test_phone_with_formatting(self):
        """Test phone with formatting characters."""
        result = validate_phone("(123) 456-7890", "Phone")
        assert result == "(123) 456-7890"

    def test_invalid_phone_format_raises(self):
        """Test invalid phone format raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_phone("abc123", "Phone")
        assert exc.value.status_code == 400

    def test_too_short_phone_raises(self):
        """Test phone too short raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_phone("123", "Phone")
        assert exc.value.status_code == 400

    def test_empty_phone_with_allow_empty(self):
        """Test empty phone with allow_empty returns None."""
        result = validate_phone("", "Phone", allow_empty=True)
        assert result is None


class TestValidateID:
    """Test ID validation."""

    def test_valid_id(self):
        """Test valid ID passes."""
        result = validate_id(123, "ID")
        assert result == 123

    def test_negative_id_raises(self):
        """Test negative ID raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_id(-1, "ID")
        assert exc.value.status_code == 400

    def test_zero_id_raises(self):
        """Test zero ID raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_id(0, "ID")
        assert exc.value.status_code == 400

    def test_zero_id_with_allow_zero(self):
        """Test zero ID with allow_zero passes."""
        result = validate_id(0, "ID", allow_zero=True)
        assert result == 0

    def test_none_id_raises(self):
        """Test None ID raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_id(None, "ID")
        assert exc.value.status_code == 400

    def test_large_id_raises(self):
        """Test extremely large ID raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_id(2**32, "ID")
        assert exc.value.status_code == 400


class TestValidatePagination:
    """Test pagination validation."""

    def test_valid_pagination(self):
        """Test valid pagination passes."""
        skip, limit = validate_pagination(10, 50)
        assert skip == 10
        assert limit == 50

    def test_negative_skip_raises(self):
        """Test negative skip raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_pagination(-1, 50)
        assert exc.value.status_code == 400

    def test_zero_limit_raises(self):
        """Test zero limit raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_pagination(0, 0)
        assert exc.value.status_code == 400

    def test_excessive_limit_raises(self):
        """Test excessive limit raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_pagination(0, 2000)
        assert exc.value.status_code == 400

    def test_excessive_skip_raises(self):
        """Test excessive skip raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_pagination(200000, 50)
        assert exc.value.status_code == 400


class TestValidateDateRange:
    """Test date range validation."""

    def test_valid_date_range(self):
        """Test valid date range passes."""
        from datetime import date

        validate_date_range(date(2024, 1, 1), date(2024, 1, 31))

    def test_invalid_date_range_raises(self):
        """Test invalid date range raises error."""
        from datetime import date

        with pytest.raises(HTTPException) as exc:
            validate_date_range(date(2024, 1, 31), date(2024, 1, 1))
        assert exc.value.status_code == 400

    def test_same_dates_pass(self):
        """Test same start and end dates pass."""
        from datetime import date

        validate_date_range(date(2024, 1, 1), date(2024, 1, 1))


class TestValidateStatus:
    """Test status validation."""

    def test_valid_status(self):
        """Test valid status passes."""
        result = validate_status("new", ["new", "contacted", "qualified"])
        assert result == "new"

    def test_invalid_status_raises(self):
        """Test invalid status raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_status("invalid", ["new", "contacted"])
        assert exc.value.status_code == 400

    def test_none_status_returns_none(self):
        """Test None status returns None."""
        result = validate_status(None, ["new", "contacted"])
        assert result is None


class TestValidateSlug:
    """Test slug validation."""

    def test_valid_slug(self):
        """Test valid slug passes."""
        result = validate_slug("test-slug-123")
        assert result == "test-slug-123"

    def test_empty_slug_raises(self):
        """Test empty slug raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_slug("")
        assert exc.value.status_code == 400

    def test_too_short_slug_raises(self):
        """Test too short slug raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_slug("ab")
        assert exc.value.status_code == 400

    def test_invalid_characters_raises(self):
        """Test slug with invalid characters raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_slug("test slug!")
        assert exc.value.status_code == 400

    def test_normalizes_to_lowercase(self):
        """Test slug is normalized to lowercase."""
        result = validate_slug("Test-Slug")
        assert result == "test-slug"


class TestValidatePassword:
    """Test password validation."""

    def test_valid_password(self):
        """Test valid password passes."""
        result = validate_password("password123")
        assert result == "password123"

    def test_empty_password_raises(self):
        """Test empty password raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_password("")
        assert exc.value.status_code == 400

    def test_too_short_password_raises(self):
        """Test too short password raises error."""
        with pytest.raises(HTTPException) as exc:
            validate_password("short")
        assert exc.value.status_code == 400

    def test_too_long_password_raises(self):
        """Test too long password raises error."""
        long_password = "a" * 200
        with pytest.raises(HTTPException) as exc:
            validate_password(long_password)
        assert exc.value.status_code == 400
