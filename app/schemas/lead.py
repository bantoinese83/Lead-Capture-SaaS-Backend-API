from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, field_validator, model_validator


class LeadBase(BaseModel):
    """Base lead schema with common fields."""

    name: str
    email: EmailStr | None = None
    phone: str | None = None
    company: str | None = None
    status: str = "new"
    source: str | None = None
    notes: str | None = None
    metadata: dict[str, Any] | None = None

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

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str | None) -> str | None:
        """Validate email with edge case handling."""
        if v is None:
            return None
        v = v.strip().lower()
        if not v:
            return None
        if len(v) > 255:
            raise ValueError("Email must be at most 255 characters")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str | None) -> str | None:
        """Validate phone with edge case handling."""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if len(v) > 20:
            raise ValueError("Phone must be at most 20 characters")
        return v

    @field_validator("company")
    @classmethod
    def validate_company(cls, v: str | None) -> str | None:
        """Validate company with edge case handling."""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if len(v) > 255:
            raise ValueError("Company must be at most 255 characters")
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        """Validate status with edge case handling."""
        valid_statuses = ["new", "contacted", "qualified", "converted", "lost"]
        v = v.strip().lower()
        if v not in valid_statuses:
            raise ValueError(f"Status must be one of: {', '.join(valid_statuses)}")
        return v

    @field_validator("source")
    @classmethod
    def validate_source(cls, v: str | None) -> str | None:
        """Validate source with edge case handling."""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if len(v) > 100:
            raise ValueError("Source must be at most 100 characters")
        return v

    @field_validator("notes")
    @classmethod
    def validate_notes(cls, v: str | None) -> str | None:
        """Validate notes with edge case handling."""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if len(v) > 5000:
            raise ValueError("Notes must be at most 5000 characters")
        return v

    @field_validator("metadata")
    @classmethod
    def validate_metadata(cls, v: dict[str, Any] | None) -> dict[str, Any] | None:
        """Validate metadata with edge case handling."""
        if v is None:
            return None
        if len(v) > 100:
            raise ValueError("Metadata cannot contain more than 100 keys")

        # Check for excessive nesting
        def _check_depth(obj: Any, depth: int = 0) -> None:
            if depth > 10:
                raise ValueError("Metadata nesting is too deep")
            if isinstance(obj, dict):
                for value in obj.values():
                    _check_depth(value, depth + 1)
            elif isinstance(obj, list):
                for item in obj:
                    _check_depth(item, depth + 1)

        _check_depth(v)
        return v


class LeadCreate(LeadBase):
    """Schema for lead creation."""

    client_id: int | None = None

    @field_validator("client_id")
    @classmethod
    def validate_client_id(cls, v: int | None) -> int | None:
        """Validate client_id with edge case handling."""
        if v is not None:
            if v <= 0:
                raise ValueError("Client ID must be positive")
            if v > 2**31 - 1:
                raise ValueError("Client ID is too large")
        return v


class LeadCapture(BaseModel):
    """Schema for public lead capture (form submissions)."""

    name: str
    email: EmailStr | None = None
    phone: str | None = None
    company: str | None = None
    metadata: dict[str, Any] | None = None


class LeadUpdate(BaseModel):
    """Schema for lead updates."""

    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    company: str | None = None
    status: str | None = None
    client_id: int | None = None
    notes: str | None = None
    metadata: dict[str, Any] | None = None


class LeadInDB(LeadBase):
    """Lead schema as stored in database."""

    id: int
    user_id: int
    client_id: int | None = None
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None

    @model_validator(mode="before")
    @classmethod
    def map_extra_data(cls, data: Any) -> Any:
        """Map extra_data from model to metadata in schema."""
        if isinstance(data, dict):
            if "extra_data" in data and "metadata" not in data:
                data["metadata"] = data.pop("extra_data")
        elif hasattr(data, "extra_data"):
            # For ORM objects
            if not hasattr(data, "metadata"):
                data.metadata = data.extra_data
        return data

    class Config:
        from_attributes = True


class Lead(LeadInDB):
    """Lead schema for API responses."""

    pass
