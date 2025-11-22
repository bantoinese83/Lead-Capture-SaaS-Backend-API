import re
from datetime import datetime
from typing import Any

from pydantic import BaseModel, field_validator


class LandingPageBase(BaseModel):
    """Base landing page schema with common fields."""

    name: str
    slug: str
    title: str | None = None
    description: str | None = None
    form_config: dict[str, Any] | None = None
    styling: dict[str, Any] | None = None
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate name with edge case handling."""
        if not v:
            raise ValueError("Name cannot be empty")
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be whitespace only")
        if len(v) > 255:
            raise ValueError("Name must be at most 255 characters")
        return v

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        """Validate slug with edge case handling."""
        if not v:
            raise ValueError("Slug cannot be empty")
        v = v.strip().lower()
        if len(v) < 3:
            raise ValueError("Slug must be at least 3 characters")
        if len(v) > 100:
            raise ValueError("Slug must be at most 100 characters")
        if not re.match(r"^[a-z0-9_-]+$", v):
            raise ValueError(
                "Slug can only contain lowercase letters, numbers, hyphens, and underscores"
            )
        return v

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        """Validate title with edge case handling."""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if len(v) > 255:
            raise ValueError("Title must be at most 255 characters")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str | None) -> str | None:
        """Validate description with edge case handling."""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if len(v) > 2000:
            raise ValueError("Description must be at most 2000 characters")
        return v

    @field_validator("form_config", "styling")
    @classmethod
    def validate_dict_fields(cls, v: dict[str, Any] | None) -> dict[str, Any] | None:
        """Validate dictionary fields with edge case handling."""
        if v is None:
            return None
        if len(v) > 100:
            raise ValueError("Dictionary cannot contain more than 100 keys")

        # Check for excessive nesting
        def _check_depth(obj: Any, depth: int = 0) -> None:
            if depth > 10:
                raise ValueError("Dictionary nesting is too deep")
            if isinstance(obj, dict):
                for value in obj.values():
                    _check_depth(value, depth + 1)
            elif isinstance(obj, list):
                for item in obj:
                    _check_depth(item, depth + 1)

        _check_depth(v)
        return v


class LandingPageCreate(LandingPageBase):
    """Schema for landing page creation."""

    pass


class LandingPageUpdate(BaseModel):
    """Schema for landing page updates."""

    name: str | None = None
    slug: str | None = None
    title: str | None = None
    description: str | None = None
    form_config: dict[str, Any] | None = None
    styling: dict[str, Any] | None = None
    is_active: bool | None = None


class LandingPageInDB(LandingPageBase):
    """Landing page schema as stored in database."""

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LandingPage(LandingPageInDB):
    """Landing page schema for API responses."""

    pass
