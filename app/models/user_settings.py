from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Integer
from sqlmodel import Column, Field, ForeignKey, SQLModel

if TYPE_CHECKING:
    pass


class UserSettings(SQLModel, table=True):
    """User settings model for storing user preferences and configuration."""

    __tablename__ = "user_settings"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(
        sa_column=Column(
            Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
        )
    )
    timezone: str | None = Field(default="UTC")
    date_format: str | None = Field(default="YYYY-MM-DD")
    time_format: str | None = Field(default="24h")  # 12h or 24h
    language: str | None = Field(default="en")
    notifications_enabled: bool = Field(default=True)
    email_notifications: bool = Field(default=True)
    default_client_id: int | None = None  # Default client for auto-assigning leads
    extra_settings: dict[str, Any] | None = Field(
        default=None, sa_column=Column(JSON)
    )  # Additional settings as JSON (renamed from metadata to avoid conflict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = Field(default_factory=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<UserSettings(id={self.id}, user_id={self.user_id})>"
