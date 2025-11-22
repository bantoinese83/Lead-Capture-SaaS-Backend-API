"""Tests for leads API endpoints - golden path and edge cases."""

from fastapi.testclient import TestClient


class TestLeadsGoldenPath:
    """Test leads API golden path scenarios."""

    def test_create_lead_success(self, client: TestClient, auth_headers, test_client):
        """Test successful lead creation."""
        response = client.post(
            "/api/v1/leads",
            json={
                "name": "New Lead",
                "email": "lead@example.com",
                "phone": "1234567890",
                "company": "Test Company",
                "status": "new",
                "client_id": test_client.id,
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Lead"
        assert data["email"] == "lead@example.com"

    def test_get_leads_success(self, client: TestClient, auth_headers, test_lead):
        """Test getting all leads."""
        response = client.get("/api/v1/leads", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_lead_by_id(self, client: TestClient, auth_headers, test_lead):
        """Test getting lead by ID."""
        response = client.get(f"/api/v1/leads/{test_lead.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_lead.id

    def test_update_lead_success(self, client: TestClient, auth_headers, test_lead):
        """Test successful lead update."""
        response = client.patch(
            f"/api/v1/leads/{test_lead.id}",
            json={"name": "Updated Lead", "status": "contacted"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Lead"
        assert data["status"] == "contacted"

    def test_delete_lead_success(self, client: TestClient, auth_headers, test_lead):
        """Test successful lead deletion."""
        response = client.delete(f"/api/v1/leads/{test_lead.id}", headers=auth_headers)
        assert response.status_code == 204

    def test_capture_lead_success(self, client: TestClient, test_user):
        """Test successful lead capture."""
        response = client.post(
            "/api/v1/leads/capture",
            params={"user_id": test_user.id, "source": "form"},
            json={
                "name": "Captured Lead",
                "email": "captured@example.com",
                "phone": "9876543210",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Captured Lead"
        assert data["status"] == "new"


class TestLeadsEdgeCases:
    """Test leads API edge cases."""

    def test_create_lead_no_auth(self, client: TestClient):
        """Test creating lead without authentication."""
        response = client.post(
            "/api/v1/leads",
            json={"name": "Test Lead"},
        )
        assert response.status_code == 403

    def test_create_lead_invalid_client(self, client: TestClient, auth_headers):
        """Test creating lead with invalid client_id."""
        response = client.post(
            "/api/v1/leads",
            json={
                "name": "Test Lead",
                "client_id": 99999,
            },
            headers=auth_headers,
        )
        assert response.status_code == 404

    def test_create_lead_empty_name(self, client: TestClient, auth_headers):
        """Test creating lead with empty name."""
        response = client.post(
            "/api/v1/leads",
            json={"name": ""},
            headers=auth_headers,
        )
        assert response.status_code == 422  # Validation error

    def test_create_lead_invalid_status(self, client: TestClient, auth_headers):
        """Test creating lead with invalid status."""
        response = client.post(
            "/api/v1/leads",
            json={
                "name": "Test Lead",
                "status": "invalid_status",
            },
            headers=auth_headers,
        )
        assert response.status_code == 422  # Validation error

    def test_get_lead_not_found(self, client: TestClient, auth_headers):
        """Test getting non-existent lead."""
        response = client.get("/api/v1/leads/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_get_lead_other_user(self, client: TestClient, auth_headers_user2, test_lead):
        """Test getting lead from another user."""
        response = client.get(f"/api/v1/leads/{test_lead.id}", headers=auth_headers_user2)
        assert response.status_code == 404

    def test_update_lead_not_found(self, client: TestClient, auth_headers):
        """Test updating non-existent lead."""
        response = client.patch(
            "/api/v1/leads/99999",
            json={"name": "Updated"},
            headers=auth_headers,
        )
        assert response.status_code == 404

    def test_update_lead_other_user(self, client: TestClient, auth_headers_user2, test_lead):
        """Test updating lead from another user."""
        response = client.patch(
            f"/api/v1/leads/{test_lead.id}",
            json={"name": "Updated"},
            headers=auth_headers_user2,
        )
        assert response.status_code == 404

    def test_delete_lead_not_found(self, client: TestClient, auth_headers):
        """Test deleting non-existent lead."""
        response = client.delete("/api/v1/leads/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_get_leads_with_filters(self, client: TestClient, auth_headers, test_lead):
        """Test getting leads with filters."""
        response = client.get(
            "/api/v1/leads",
            params={"status": "new", "limit": 10},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_leads_invalid_date_range(self, client: TestClient, auth_headers):
        """Test getting leads with invalid date range."""
        response = client.get(
            "/api/v1/leads",
            params={
                "start_date": "2024-12-31",
                "end_date": "2024-01-01",
            },
            headers=auth_headers,
        )
        assert response.status_code == 400

    def test_get_leads_invalid_status(self, client: TestClient, auth_headers):
        """Test getting leads with invalid status filter."""
        response = client.get(
            "/api/v1/leads",
            params={"status": "invalid_status"},
            headers=auth_headers,
        )
        assert response.status_code == 400

    def test_get_leads_negative_skip(self, client: TestClient, auth_headers):
        """Test getting leads with negative skip."""
        response = client.get(
            "/api/v1/leads",
            params={"skip": -1},
            headers=auth_headers,
        )
        # Should be handled (converted to 0)
        assert response.status_code == 200

    def test_get_leads_excessive_limit(self, client: TestClient, auth_headers):
        """Test getting leads with excessive limit."""
        response = client.get(
            "/api/v1/leads",
            params={"limit": 10000},
            headers=auth_headers,
        )
        # Should be capped
        assert response.status_code == 200

    def test_capture_lead_invalid_user(self, client: TestClient):
        """Test capturing lead with invalid user_id."""
        response = client.post(
            "/api/v1/leads/capture",
            params={"user_id": 0},
            json={"name": "Test Lead"},
        )
        assert response.status_code == 404

    def test_capture_lead_nonexistent_user(self, client: TestClient):
        """Test capturing lead with non-existent user."""
        response = client.post(
            "/api/v1/leads/capture",
            params={"user_id": 99999},
            json={"name": "Test Lead"},
        )
        assert response.status_code == 404

    def test_capture_lead_empty_name(self, client: TestClient, test_user):
        """Test capturing lead with empty name."""
        response = client.post(
            "/api/v1/leads/capture",
            params={"user_id": test_user.id},
            json={"name": ""},
        )
        assert response.status_code == 422  # Validation error

    def test_capture_lead_inactive_user(self, client: TestClient, inactive_user):
        """Test capturing lead with inactive user."""
        response = client.post(
            "/api/v1/leads/capture",
            params={"user_id": inactive_user.id},
            json={"name": "Test Lead"},
        )
        assert response.status_code == 400
