from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.user_settings import UserSettings, UserSettingsUpdate
from app.services.user_settings_service import UserSettingsService

router = APIRouter()


@router.get(
    "",
    response_model=UserSettings,
    summary="Get user settings",
    description="Get current user's settings. If settings don't exist, default settings will be created and returned.",
    response_description="User settings",
    tags=["settings"],
    operation_id="get_user_settings",
    responses={
        200: {
            "description": "User settings",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "user_id": 1,
                        "timezone": "UTC",
                        "date_format": "YYYY-MM-DD",
                        "time_format": "24h",
                        "language": "en",
                        "notifications_enabled": True,
                        "email_notifications": True,
                        "default_client_id": None,
                        "extra_settings": None,
                        "created_at": "2024-01-01T00:00:00",
                        "updated_at": "2024-01-01T00:00:00",
                    }
                }
            },
        },
    },
)
def get_user_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserSettings:
    """
    Get current user's settings.

    Returns the user's settings. If settings don't exist, default settings will be
    automatically created and returned.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return UserSettingsService.get_or_create(db, current_user.id)


@router.patch(
    "",
    response_model=UserSettings,
    summary="Update user settings",
    description="Update current user's settings. Only provided fields will be updated. If settings don't exist, they will be created.",
    response_description="Updated user settings",
    tags=["settings"],
    operation_id="update_user_settings",
    responses={
        200: {"description": "Settings updated successfully"},
    },
)
def update_user_settings(
    settings_in: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserSettings:
    """
    Update current user's settings.

    All fields are optional - only provided fields will be updated:
    - **timezone**: Timezone (e.g., "UTC", "America/New_York")
    - **date_format**: Date format (e.g., "YYYY-MM-DD", "MM/DD/YYYY")
    - **time_format**: Time format ("12h" or "24h")
    - **language**: Language code (e.g., "en", "es")
    - **notifications_enabled**: Enable/disable notifications
    - **email_notifications**: Enable/disable email notifications
    - **default_client_id**: Default client ID for new leads
    - **extra_settings**: Additional settings as JSON object

    If settings don't exist, they will be created with provided values and defaults.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return UserSettingsService.update(db, current_user.id, settings_in)
