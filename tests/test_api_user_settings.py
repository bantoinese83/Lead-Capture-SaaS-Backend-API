"""Tests for user settings API."""

import pytest
from fastapi import status

from app.services.user_settings_service import UserSettingsService


class TestUserSettingsGoldenPath:
    """Test user settings golden path scenarios."""

    def test_get_user_settings_creates_default(self, client, auth_headers, test_user):
        """Test getting user settings creates default if not exists."""
        response = client.get(
            "/api/v1/settings",
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["user_id"] == test_user.id
        assert data["timezone"] == "UTC"
        assert data["date_format"] == "YYYY-MM-DD"
        assert data["time_format"] == "24h"
        assert data["language"] == "en"
        assert data["notifications_enabled"] is True

    def test_get_user_settings_existing(self, client, auth_headers, db_session, test_user):
        """Test getting existing user settings."""
        # Create settings first
        settings = UserSettingsService.get_or_create(db_session, test_user.id)

        response = client.get(
            "/api/v1/settings",
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == settings.id
        assert data["user_id"] == test_user.id

    def test_update_user_settings_success(self, client, auth_headers, db_session, test_user):
        """Test successful user settings update."""
        # Create settings first
        UserSettingsService.get_or_create(db_session, test_user.id)

        update_data = {
            "timezone": "America/New_York",
            "date_format": "MM/DD/YYYY",
            "time_format": "12h",
            "language": "es",
            "notifications_enabled": False,
        }

        response = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json=update_data,
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["timezone"] == "America/New_York"
        assert data["date_format"] == "MM/DD/YYYY"
        assert data["time_format"] == "12h"
        assert data["language"] == "es"
        assert data["notifications_enabled"] is False

    def test_update_user_settings_partial(self, client, auth_headers, db_session, test_user):
        """Test partial update of user settings."""
        # Create settings first
        UserSettingsService.get_or_create(db_session, test_user.id)

        # Update only timezone
        response = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json={"timezone": "Europe/London"},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["timezone"] == "Europe/London"
        # Other fields should remain unchanged
        assert data["date_format"] == "YYYY-MM-DD"
        assert data["time_format"] == "24h"

    def test_update_user_settings_creates_if_not_exists(self, client, auth_headers, test_user):
        """Test that updating settings creates them if they don't exist."""
        response = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json={"timezone": "Asia/Tokyo"},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["timezone"] == "Asia/Tokyo"
        assert data["user_id"] == test_user.id


class TestUserSettingsEdgeCases:
    """Test user settings edge case scenarios."""

    def test_get_user_settings_unauthorized(self, client):
        """Test getting settings without authentication."""
        response = client.get("/api/v1/settings")
        # FastAPI returns 403 for missing auth, 401 is also acceptable
        assert response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)

    def test_update_user_settings_unauthorized(self, client):
        """Test updating settings without authentication."""
        response = client.patch(
            "/api/v1/settings",
            json={"timezone": "UTC"},
        )
        # FastAPI returns 403 for missing auth, 401 is also acceptable
        assert response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)

    def test_update_user_settings_invalid_time_format(
        self, client, auth_headers, db_session, test_user
    ):
        """Test updating settings with invalid time format."""
        UserSettingsService.get_or_create(db_session, test_user.id)

        response = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json={"time_format": "invalid"},
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_update_user_settings_valid_time_formats(
        self, client, auth_headers, db_session, test_user
    ):
        """Test updating settings with valid time formats."""
        UserSettingsService.get_or_create(db_session, test_user.id)

        # Test 12h format
        response1 = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json={"time_format": "12h"},
        )
        assert response1.status_code == status.HTTP_200_OK
        assert response1.json()["time_format"] == "12h"

        # Test 24h format
        response2 = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json={"time_format": "24h"},
        )
        assert response2.status_code == status.HTTP_200_OK
        assert response2.json()["time_format"] == "24h"

    def test_update_user_settings_extra_settings(self, client, auth_headers, db_session, test_user):
        """Test updating extra_settings JSON field."""
        UserSettingsService.get_or_create(db_session, test_user.id)

        extra_data = {
            "theme": "dark",
            "items_per_page": 50,
            "custom_field": "value",
        }

        response = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json={"extra_settings": extra_data},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["extra_settings"] == extra_data
        assert data["extra_settings"]["theme"] == "dark"

    def test_update_user_settings_default_client_id(
        self, client, auth_headers, db_session, test_user, test_client
    ):
        """Test updating default_client_id."""
        UserSettingsService.get_or_create(db_session, test_user.id)

        response = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json={"default_client_id": test_client.id},
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["default_client_id"] == test_client.id

    def test_update_user_settings_null_values(self, client, auth_headers, db_session, test_user):
        """Test that null values are handled correctly."""
        # Create settings with values
        settings = UserSettingsService.get_or_create(db_session, test_user.id)
        settings.timezone = "America/New_York"
        settings.language = "es"
        db_session.commit()

        # Update with None values
        response = client.patch(
            "/api/v1/settings",
            headers=auth_headers,
            json={"timezone": None, "language": None},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        # None values should be preserved
        assert data["timezone"] is None or data["timezone"] == "UTC"  # May revert to default
        assert data["language"] is None or data["language"] == "en"  # May revert to default


class TestUserSettingsService:
    """Test user settings service methods."""

    def test_get_by_user_id_nonexistent(self, db_session, test_user):
        """Test getting settings for user that doesn't have any."""
        settings = UserSettingsService.get_by_user_id(db_session, test_user.id)
        assert settings is None

    def test_get_or_create_creates_default(self, db_session, test_user):
        """Test that get_or_create creates default settings."""
        settings = UserSettingsService.get_or_create(db_session, test_user.id)
        assert settings is not None
        assert settings.user_id == test_user.id
        assert settings.timezone == "UTC"
        assert settings.date_format == "YYYY-MM-DD"
        assert settings.time_format == "24h"
        assert settings.language == "en"
        assert settings.notifications_enabled is True

    def test_get_or_create_returns_existing(self, db_session, test_user):
        """Test that get_or_create returns existing settings."""
        # Create settings
        settings1 = UserSettingsService.get_or_create(db_session, test_user.id)
        settings_id = settings1.id

        # Get again - should return same instance
        settings2 = UserSettingsService.get_or_create(db_session, test_user.id)
        assert settings2.id == settings_id
        assert settings2 is settings1

    def test_update_creates_if_not_exists(self, db_session, test_user):
        """Test that update creates settings if they don't exist."""
        from app.schemas.user_settings import UserSettingsUpdate

        update_data = UserSettingsUpdate(timezone="Europe/Paris")
        settings = UserSettingsService.update(db_session, test_user.id, update_data)

        assert settings is not None
        assert settings.user_id == test_user.id
        assert settings.timezone == "Europe/Paris"

    def test_update_modifies_existing(self, db_session, test_user):
        """Test that update modifies existing settings."""
        # Create settings
        UserSettingsService.get_or_create(db_session, test_user.id)

        # Update
        from app.schemas.user_settings import UserSettingsUpdate

        update_data = UserSettingsUpdate(timezone="Asia/Tokyo", language="ja")
        settings = UserSettingsService.update(db_session, test_user.id, update_data)

        assert settings.timezone == "Asia/Tokyo"
        assert settings.language == "ja"

    def test_update_nonexistent_user(self, db_session):
        """Test updating settings for non-existent user."""
        from app.schemas.user_settings import UserSettingsUpdate

        update_data = UserSettingsUpdate(timezone="UTC")
        with pytest.raises(Exception):  # Should raise NotFoundError
            UserSettingsService.update(db_session, 99999, update_data)
