"""Input validation utilities for edge case handling."""

import re
from typing import Any

from fastapi import HTTPException, status


def validate_string(
    value: str | None,
    field_name: str,
    min_length: int = 1,
    max_length: int = 1000,
    allow_empty: bool = False,
) -> str | None:
    """Validate string input with edge case handling."""
    if value is None:
        return None if allow_empty else None

    # Strip whitespace
    value = value.strip()

    # Check empty after strip
    if not value and not allow_empty:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} cannot be empty or whitespace only",
        )

    # Check length
    if len(value) < min_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} must be at least {min_length} characters",
        )

    if len(value) > max_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} must be at most {max_length} characters",
        )

    return value


def validate_email(
    email: str | None, field_name: str = "Email", allow_empty: bool = False
) -> str | None:
    """Validate email format with edge case handling."""
    if not email:
        return None if allow_empty else None

    email = email.strip().lower()

    if not email and not allow_empty:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} cannot be empty",
        )

    # Basic email validation pattern
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(email_pattern, email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field_name.lower()} format",
        )

    # Check length
    if len(email) > 255:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} is too long (max 255 characters)",
        )

    return email


def validate_phone(
    phone: str | None, field_name: str = "Phone", allow_empty: bool = True
) -> str | None:
    """Validate phone number format with edge case handling."""
    if not phone:
        return None if allow_empty else None

    phone = phone.strip()

    if not phone and not allow_empty:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} cannot be empty",
        )

    # Remove common phone formatting characters
    phone_clean = re.sub(r"[\s\-\(\)\+]", "", phone)

    # Check if it's all digits (with optional leading +)
    if not re.match(r"^\+?\d{7,15}$", phone_clean):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field_name.lower()} format (7-15 digits required)",
        )

    # Check length
    if len(phone) > 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} is too long (max 20 characters)",
        )

    return phone


def validate_id(id_value: int | None, field_name: str = "ID", allow_zero: bool = False) -> int:
    """Validate ID with edge case handling."""
    if id_value is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} is required",
        )

    if id_value < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} cannot be negative",
        )

    if id_value == 0 and not allow_zero:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} cannot be zero",
        )

    # Check for unreasonably large IDs (potential overflow)
    if id_value > 2**31 - 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} is too large",
        )

    return id_value


def validate_date_range(start_date: Any, end_date: Any) -> None:
    """Validate date range with edge case handling."""
    if start_date and end_date and end_date < start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be after or equal to start date",
        )


def validate_pagination(skip: int, limit: int, max_limit: int = 1000) -> tuple[int, int]:
    """Validate pagination parameters with edge case handling."""
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skip cannot be negative",
        )

    if limit < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit must be at least 1",
        )

    if limit > max_limit:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Limit cannot exceed {max_limit}",
        )

    # Prevent excessive skip values that could cause performance issues
    if skip > 100000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skip value is too large",
        )

    return skip, limit


def validate_status(
    status_value: str | None, valid_statuses: list[str], field_name: str = "Status"
) -> str | None:
    """Validate status value against allowed values."""
    if status_value is None:
        return None

    status_value = status_value.strip().lower()

    if status_value not in [s.lower() for s in valid_statuses]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field_name.lower()}. Must be one of: {', '.join(valid_statuses)}",
        )

    return status_value


def validate_slug(slug: str, field_name: str = "Slug") -> str:
    """Validate URL slug format."""
    if not slug:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} cannot be empty",
        )

    slug = slug.strip().lower()

    # Check length
    if len(slug) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} must be at least 3 characters",
        )

    if len(slug) > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} must be at most 100 characters",
        )

    # Check format (alphanumeric, hyphens, underscores only)
    if not re.match(r"^[a-z0-9_-]+$", slug):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} can only contain lowercase letters, numbers, hyphens, and underscores",
        )

    return slug


def sanitize_dict(
    data: dict[str, Any] | None, max_depth: int = 10, max_keys: int = 100
) -> dict[str, Any] | None:
    """Sanitize dictionary input to prevent excessive nesting or size."""
    if data is None:
        return None

    if len(data) > max_keys:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Metadata cannot contain more than {max_keys} keys",
        )

    def _check_depth(obj: Any, depth: int = 0) -> None:
        if depth > max_depth:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Metadata nesting is too deep",
            )

        if isinstance(obj, dict):
            for value in obj.values():
                _check_depth(value, depth + 1)
        elif isinstance(obj, list):
            for item in obj:
                _check_depth(item, depth + 1)

    _check_depth(data)
    return data


def validate_password(password: str, min_length: int = 8, max_length: int = 128) -> str:
    """Validate password strength."""
    if not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password cannot be empty",
        )

    if len(password) < min_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Password must be at least {min_length} characters",
        )

    if len(password) > max_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Password must be at most {max_length} characters",
        )

    return password
