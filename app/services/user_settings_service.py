from datetime import datetime

from sqlmodel import Session, select

from app.core.exceptions import NotFoundError
from app.models.user import User
from app.models.user_settings import UserSettings
from app.schemas.user_settings import UserSettingsCreate, UserSettingsUpdate


class UserSettingsService:
    """Service for user settings management."""

    @staticmethod
    def get_by_user_id(db: Session, user_id: int) -> UserSettings | None:
        """Get user settings by user ID."""
        stmt = select(UserSettings).where(UserSettings.user_id == user_id)
        return db.exec(stmt).first()

    @staticmethod
    def get_or_create(db: Session, user_id: int) -> UserSettings:
        """Get user settings or create default if not exists."""
        settings = UserSettingsService.get_by_user_id(db, user_id)
        if settings:
            return settings

        # Create default settings
        default_settings = UserSettingsCreate()
        settings = UserSettings(**default_settings.model_dump(), user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)
        return settings

    @staticmethod
    def update(db: Session, user_id: int, settings_in: UserSettingsUpdate) -> UserSettings:
        """Update user settings."""
        # Verify user exists
        user = db.get(User, user_id)
        if not user:
            raise NotFoundError("User")

        # Get or create settings
        settings = UserSettingsService.get_or_create(db, user_id)

        # Update fields
        update_data = settings_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(settings, field, value)

        settings.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(settings)
        return settings
