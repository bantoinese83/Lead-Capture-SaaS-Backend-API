"""Comprehensive API tests to achieve 100% coverage."""

from fastapi.testclient import TestClient


class TestLeadsAPIComprehensive:
    """Comprehensive tests for leads API."""

    def test_get_leads_with_all_filters(self, client: TestClient, auth_headers, test_lead):
        """Test get_leads with all filters."""
        response = client.get(
            "/api/v1/leads",
            params={
                "skip": 0,
                "limit": 10,
                "client_id": test_lead.client_id,
                "status": "new",
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200

    def test_update_lead_with_metadata(self, client: TestClient, auth_headers, test_lead):
        """Test updating lead with metadata."""
        response = client.patch(
            f"/api/v1/leads/{test_lead.id}",
            json={
                "name": "Updated",
                "metadata": {"new": "data"},
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Updated"

    def test_capture_lead_with_metadata(self, client: TestClient, test_user):
        """Test capturing lead with metadata."""
        response = client.post(
            "/api/v1/leads/capture",
            params={"user_id": test_user.id},
            json={
                "name": "Captured",
                "metadata": {"source": "website"},
            },
        )
        assert response.status_code == 201

    def test_webhook_capture_success(self, client: TestClient, test_user):
        """Test webhook capture endpoint."""
        response = client.post(
            "/api/v1/leads/webhook",
            params={"user_id": test_user.id},
            json={
                "name": "Webhook Lead",
                "email": "webhook@example.com",
            },
        )
        assert response.status_code == 201

    def test_webhook_capture_invalid_user(self, client: TestClient):
        """Test webhook capture with invalid user."""
        response = client.post(
            "/api/v1/leads/webhook",
            params={"user_id": 0},
            json={"name": "Test"},
        )
        assert response.status_code == 404


class TestClientsAPIComprehensive:
    """Comprehensive tests for clients API."""

    def test_create_client_all_fields(self, client: TestClient, auth_headers):
        """Test creating client with all fields."""
        response = client.post(
            "/api/v1/clients",
            json={
                "name": "Full Client",
                "email": "client@example.com",
                "phone": "1234567890",
                "status": "active",
                "notes": "Some notes",
            },
            headers=auth_headers,
        )
        assert response.status_code == 201

    def test_update_client_all_fields(self, client: TestClient, auth_headers, test_client):
        """Test updating client with all fields."""
        response = client.patch(
            f"/api/v1/clients/{test_client.id}",
            json={
                "name": "Updated",
                "email": "updated@example.com",
                "phone": "9999999999",
                "status": "inactive",
                "notes": "Updated notes",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200


class TestLandingPagesAPIComprehensive:
    """Comprehensive tests for landing pages API."""

    def test_create_landing_page_all_fields(self, client: TestClient, auth_headers):
        """Test creating landing page with all fields."""
        response = client.post(
            "/api/v1/landing-pages",
            json={
                "name": "Full Page",
                "slug": "full-page",
                "title": "Full Title",
                "description": "Full description",
                "form_config": {"fields": ["name"]},
                "styling": {"color": "blue"},
                "is_active": True,
            },
            headers=auth_headers,
        )
        assert response.status_code == 201

    def test_update_landing_page_all_fields(self, client: TestClient, auth_headers):
        """Test updating landing page with all fields."""
        # Create first
        create_response = client.post(
            "/api/v1/landing-pages",
            json={
                "name": "Test Page",
                "slug": "test-page",
            },
            headers=auth_headers,
        )
        page_id = create_response.json()["id"]

        # Update
        response = client.patch(
            f"/api/v1/landing-pages/{page_id}",
            json={
                "name": "Updated",
                "slug": "updated-page",
                "title": "Updated Title",
                "description": "Updated description",
                "form_config": {"new": "config"},
                "styling": {"new": "style"},
                "is_active": False,
            },
            headers=auth_headers,
        )
        assert response.status_code == 200


class TestDashboardAPIComprehensive:
    """Comprehensive tests for dashboard API."""

    def test_get_statistics_with_leads(self, client: TestClient, auth_headers, test_lead):
        """Test getting statistics with leads."""
        response = client.get("/api/v1/dashboard/statistics", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_leads" in data
        assert data["total_leads"] >= 1

    def test_get_statistics_with_date_range(self, client: TestClient, auth_headers):
        """Test getting statistics with date range."""
        response = client.get(
            "/api/v1/dashboard/statistics",
            params={
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200


class TestAuthAPIComprehensive:
    """Comprehensive tests for auth API."""

    def test_signup_all_fields(self, client: TestClient):
        """Test signup with all fields."""
        response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": "comprehensive@example.com",
                "password": "password123",
                "full_name": "Comprehensive User",
            },
        )
        assert response.status_code == 201

    def test_get_current_user_info(self, client: TestClient, auth_headers):
        """Test getting current user info."""
        response = client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "email" in data
        assert "id" in data
