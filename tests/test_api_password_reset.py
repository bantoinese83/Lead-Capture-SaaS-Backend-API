"""Tests for password reset functionality."""

from datetime import datetime, timedelta

from fastapi import status

from app.services.user_service import UserService


class TestPasswordResetGoldenPath:
    """Test password reset golden path scenarios."""

    def test_forgot_password_success(self, client, db_session, test_user):
        """Test successful password reset request."""
        response = client.post(
            "/api/v1/auth/forgot-password",
            json={"email": test_user.email},
        )
        assert response.status_code == status.HTTP_200_OK
        assert "password reset link has been sent" in response.json()["message"].lower()

        # Verify token was generated
        db_session.refresh(test_user)
        assert test_user.password_reset_token is not None
        assert test_user.password_reset_expires is not None

    def test_forgot_password_nonexistent_email(self, client):
        """Test password reset request with non-existent email (should not reveal if user exists)."""
        response = client.post(
            "/api/v1/auth/forgot-password",
            json={"email": "nonexistent@example.com"},
        )
        # Should return success to prevent email enumeration
        assert response.status_code == status.HTTP_200_OK
        assert "password reset link has been sent" in response.json()["message"].lower()

    def test_reset_password_success(self, client, db_session, test_user):
        """Test successful password reset with valid token."""
        # Generate reset token
        UserService.request_password_reset(db_session, test_user.email)
        db_session.refresh(test_user)

        assert test_user.password_reset_token is not None
        assert test_user.password_reset_expires is not None

        # Reset password
        new_password = "NewPass123!"  # Shorter password for bcrypt limit
        response = client.post(
            "/api/v1/auth/reset-password",
            json={
                "token": test_user.password_reset_token,
                "new_password": new_password,
            },
        )
        assert response.status_code == status.HTTP_200_OK
        assert "Password has been reset successfully" in response.json()["message"]

        # Verify new password works
        authenticated = UserService.authenticate(db_session, test_user.email, new_password)
        assert authenticated is not None
        assert authenticated.id == test_user.id

        # Verify reset token is cleared
        db_session.refresh(test_user)
        assert test_user.password_reset_token is None
        assert test_user.password_reset_expires is None


class TestPasswordResetEdgeCases:
    """Test password reset edge case scenarios."""

    def test_forgot_password_empty_email(self, client):
        """Test password reset request with empty email."""
        response = client.post(
            "/api/v1/auth/forgot-password",
            json={"email": ""},
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_forgot_password_invalid_email_format(self, client):
        """Test password reset request with invalid email format."""
        response = client.post(
            "/api/v1/auth/forgot-password",
            json={"email": "invalid-email"},
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_reset_password_invalid_token(self, client):
        """Test password reset with invalid token."""
        response = client.post(
            "/api/v1/auth/reset-password",
            json={
                "token": "invalid-token-12345",
                "new_password": "NewPass123!",
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Invalid or expired reset token" in response.json()["detail"]

    def test_reset_password_expired_token(self, client, db_session, test_user):
        """Test password reset with expired token."""
        # Generate reset token
        UserService.request_password_reset(db_session, test_user.email)
        db_session.refresh(test_user)

        # Manually expire the token
        test_user.password_reset_expires = datetime.utcnow() - timedelta(hours=2)
        db_session.commit()
        db_session.refresh(test_user)

        response = client.post(
            "/api/v1/auth/reset-password",
            json={
                "token": test_user.password_reset_token,
                "new_password": "NewPass123!",
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Invalid or expired reset token" in response.json()["detail"]

    def test_reset_password_empty_token(self, client):
        """Test password reset with empty token."""
        response = client.post(
            "/api/v1/auth/reset-password",
            json={
                "token": "",
                "new_password": "NewPass123!",
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_reset_password_weak_password(self, client, db_session, test_user):
        """Test password reset with weak password."""
        UserService.request_password_reset(db_session, test_user.email)
        db_session.refresh(test_user)

        response = client.post(
            "/api/v1/auth/reset-password",
            json={
                "token": test_user.password_reset_token,
                "new_password": "weak",
            },
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_reset_password_empty_password(self, client, db_session, test_user):
        """Test password reset with empty password."""
        UserService.request_password_reset(db_session, test_user.email)
        db_session.refresh(test_user)

        response = client.post(
            "/api/v1/auth/reset-password",
            json={
                "token": test_user.password_reset_token,
                "new_password": "",
            },
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_reset_password_token_reuse(self, client, db_session, test_user):
        """Test that reset token can only be used once."""
        # Generate reset token
        UserService.request_password_reset(db_session, test_user.email)
        db_session.refresh(test_user)
        token = test_user.password_reset_token

        # First reset - should succeed
        response1 = client.post(
            "/api/v1/auth/reset-password",
            json={
                "token": token,
                "new_password": "FirstReset123!",
            },
        )
        assert response1.status_code == status.HTTP_200_OK

        # Second reset with same token - should fail
        response2 = client.post(
            "/api/v1/auth/reset-password",
            json={
                "token": token,
                "new_password": "SecondReset123!",
            },
        )
        assert response2.status_code == status.HTTP_400_BAD_REQUEST
        assert "Invalid or expired reset token" in response2.json()["detail"]


class TestPasswordResetService:
    """Test password reset service methods."""

    def test_request_password_reset_generates_token(self, db_session, test_user):
        """Test that requesting password reset generates a token."""
        result = UserService.request_password_reset(db_session, test_user.email)
        assert result is True

        db_session.refresh(test_user)
        assert test_user.password_reset_token is not None
        assert test_user.password_reset_expires is not None
        assert test_user.password_reset_expires > datetime.utcnow()

    def test_request_password_reset_nonexistent_user(self, db_session):
        """Test requesting password reset for non-existent user."""
        # Should not raise error (security: don't reveal if user exists)
        result = UserService.request_password_reset(db_session, "nonexistent@example.com")
        assert result is True

    def test_reset_password_updates_password(self, db_session, test_user):
        """Test that reset password updates the password hash."""
        old_password_hash = test_user.hashed_password

        # Generate reset token
        UserService.request_password_reset(db_session, test_user.email)
        db_session.refresh(test_user)

        # Reset password
        new_password = "NewPass123!"  # Shorter password for bcrypt limit
        updated_user = UserService.reset_password(
            db_session, test_user.password_reset_token, new_password
        )

        assert updated_user.hashed_password != old_password_hash
        assert UserService.authenticate(db_session, test_user.email, new_password) is not None

    def test_reset_password_clears_token(self, db_session, test_user):
        """Test that reset password clears the reset token."""
        UserService.request_password_reset(db_session, test_user.email)
        db_session.refresh(test_user)
        token = test_user.password_reset_token

        UserService.reset_password(db_session, token, "NewSecurePass123!")
        db_session.refresh(test_user)

        assert test_user.password_reset_token is None
        assert test_user.password_reset_expires is None
