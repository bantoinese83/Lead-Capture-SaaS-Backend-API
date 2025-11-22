from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import Integer
from sqlmodel import JSON, Column, Field, ForeignKey, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.user import User


class LandingPage(SQLModel, table=True):
    """Landing page configuration model for form customization."""

    __tablename__ = "landing_pages"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(
        sa_column=Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    )

    name: str
    slug: str = Field(unique=True, index=True)
    title: str | None = None
    description: str | None = None
    form_config: dict[str, Any] | None = Field(
        default=None, sa_column=Column(JSON)
    )  # Form fields configuration
    styling: dict[str, Any] | None = Field(
        default=None, sa_column=Column(JSON)
    )  # Custom styling options
    is_active: bool = Field(default=True)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = Field(default_factory=datetime.utcnow)

    # Relationships
    user: "User" = Relationship(back_populates="landing_pages")

    def __repr__(self) -> str:
        return f"<LandingPage(id={self.id}, name={self.name}, slug={self.slug}, user_id={self.user_id})>"
