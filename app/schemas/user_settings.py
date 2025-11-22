from datetime import datetime
from typing import Any

from pydantic import BaseModel, field_validator


class UserSettingsBase(BaseModel):
    """Base user settings schema."""

    timezone: str | None = "UTC"
    date_format: str | None = "YYYY-MM-DD"
    time_format: str | None = "24h"  # 12h or 24h
    language: str | None = "en"
    notifications_enabled: bool = True
    email_notifications: bool = True
    default_client_id: int | None = None
    extra_settings: dict[str, Any] | None = None

    @field_validator("time_format")
    @classmethod
    def validate_time_format(cls, v: str | None) -> str | None:
        """Validate time format."""
        if v is None:
            return None
        if v not in ["12h", "24h"]:
            raise ValueError("Time format must be '12h' or '24h'")
        return v


class UserSettingsCreate(UserSettingsBase):
    """Schema for creating user settings."""

    pass


class UserSettingsUpdate(BaseModel):
    """Schema for updating user settings."""

    timezone: str | None = None
    date_format: str | None = None
    time_format: str | None = None
    language: str | None = None
    notifications_enabled: bool | None = None
    email_notifications: bool | None = None
    default_client_id: int | None = None
    extra_settings: dict[str, Any] | None = None

    @field_validator("time_format")
    @classmethod
    def validate_time_format(cls, v: str | None) -> str | None:
        """Validate time format."""
        if v is None:
            return None
        if v not in ["12h", "24h"]:
            raise ValueError("Time format must be '12h' or '24h'")
        return v


class UserSettings(UserSettingsBase):
    """User settings schema for API responses."""

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True
