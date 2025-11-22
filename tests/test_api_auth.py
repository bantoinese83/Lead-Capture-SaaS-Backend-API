"""Tests for authentication API endpoints - golden path and edge cases."""

from fastapi.testclient import TestClient


class TestAuthGoldenPath:
    """Test authentication API golden path scenarios."""

    def test_signup_success(self, client: TestClient):
        """Test successful user signup."""
        response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": "newuser@example.com",
                "password": "securepass123",  # Shorter for bcrypt limit
                "full_name": "New User",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["full_name"] == "New User"
        assert "id" in data
        assert "password" not in data  # Password should not be in response

    def test_login_success(self, client: TestClient, test_user):
        """Test successful user login."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "testpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_refresh_token_success(self, client: TestClient, test_user):
        """Test successful token refresh."""
        # First login
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "testpassword123"},
        )
        refresh_token = login_response.json()["refresh_token"]

        # Refresh token
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_get_current_user(self, client: TestClient, auth_headers):
        """Test getting current user info."""
        response = client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "email" in data
        assert "id" in data


class TestAuthEdgeCases:
    """Test authentication API edge cases."""

    def test_signup_duplicate_email(self, client: TestClient, test_user):
        """Test signup with duplicate email."""
        response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": test_user.email,
                "password": "password123",
                "full_name": "Duplicate User",
            },
        )
        assert response.status_code == 400

    def test_signup_empty_email(self, client: TestClient):
        """Test signup with empty email."""
        response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": "",
                "password": "password123",
                "full_name": "Test User",
            },
        )
        assert response.status_code == 422  # Validation error

    def test_signup_invalid_email(self, client: TestClient):
        """Test signup with invalid email format."""
        response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": "invalid-email",
                "password": "password123",
                "full_name": "Test User",
            },
        )
        assert response.status_code == 422  # Validation error

    def test_signup_short_password(self, client: TestClient):
        """Test signup with short password."""
        response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": "test@example.com",
                "password": "short",
                "full_name": "Test User",
            },
        )
        assert response.status_code == 422  # Validation error

    def test_login_wrong_password(self, client: TestClient, test_user):
        """Test login with wrong password."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "wrongpassword"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client: TestClient):
        """Test login with non-existent user."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "nonexistent@example.com", "password": "password123"},
        )
        assert response.status_code == 401

    def test_login_empty_email(self, client: TestClient):
        """Test login with empty email."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "", "password": "password123"},
        )
        assert response.status_code == 400

    def test_login_empty_password(self, client: TestClient, test_user):
        """Test login with empty password."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": ""},
        )
        assert response.status_code == 400

    def test_login_inactive_user(self, client: TestClient, inactive_user):
        """Test login with inactive user."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": inactive_user.email, "password": "testpassword123"},
        )
        assert response.status_code == 401

    def test_refresh_invalid_token(self, client: TestClient):
        """Test refresh with invalid token."""
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "invalid.token.here"},
        )
        assert response.status_code == 401

    def test_refresh_empty_token(self, client: TestClient):
        """Test refresh with empty token."""
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": ""},
        )
        assert response.status_code == 400

    def test_refresh_access_token(self, client: TestClient, test_user):
        """Test refresh with access token (wrong type)."""
        # Get access token
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "testpassword123"},
        )
        access_token = login_response.json()["access_token"]

        # Try to use access token as refresh token
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": access_token},
        )
        assert response.status_code == 401

    def test_get_current_user_no_token(self, client: TestClient):
        """Test getting current user without token."""
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 403

    def test_get_current_user_invalid_token(self, client: TestClient):
        """Test getting current user with invalid token."""
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = client.get("/api/v1/auth/me", headers=headers)
        assert response.status_code == 401

    def test_get_current_user_expired_token(self, client: TestClient):
        """Test getting current user with expired token."""
        # Create expired token manually
        from datetime import datetime, timedelta

        from jose import jwt

        from app.core.config import settings

        expire = datetime.utcnow() - timedelta(minutes=1)
        data = {"sub": 1, "exp": expire, "type": "access"}
        token = jwt.encode(data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/v1/auth/me", headers=headers)
        assert response.status_code == 401

    def test_get_current_user_missing_user_id(self, client: TestClient):
        """Test getting current user with token missing user_id."""
        from jose import jwt

        from app.core.config import settings

        data = {"type": "access"}  # Missing "sub"
        token = jwt.encode(data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/v1/auth/me", headers=headers)
        assert response.status_code == 401
