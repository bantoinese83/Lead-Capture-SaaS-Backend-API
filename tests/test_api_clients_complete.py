"""Complete tests for clients API endpoints."""

from fastapi.testclient import TestClient


class TestClientsAPIGoldenPath:
    """Test clients API golden path scenarios."""

    def test_create_client_success(self, client: TestClient, auth_headers):
        """Test successful client creation."""
        response = client.post(
            "/api/v1/clients",
            json={
                "name": "New Client",
                "email": "client@example.com",
                "phone": "1234567890",
                "status": "active",
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Client"
        assert "id" in data

    def test_get_clients_success(self, client: TestClient, auth_headers, test_client):
        """Test getting all clients."""
        response = client.get("/api/v1/clients", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_client_by_id(self, client: TestClient, auth_headers, test_client):
        """Test getting client by ID."""
        response = client.get(f"/api/v1/clients/{test_client.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_client.id

    def test_update_client_success(self, client: TestClient, auth_headers, test_client):
        """Test successful client update."""
        response = client.patch(
            f"/api/v1/clients/{test_client.id}",
            json={"name": "Updated Client"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Client"

    def test_delete_client_success(self, client: TestClient, auth_headers, test_client):
        """Test successful client deletion."""
        response = client.delete(f"/api/v1/clients/{test_client.id}", headers=auth_headers)
        assert response.status_code == 204

    def test_get_client_leads(self, client: TestClient, auth_headers, test_client, test_lead):
        """Test getting leads for a client."""
        response = client.get(f"/api/v1/clients/{test_client.id}/leads", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1


class TestClientsAPIEdgeCases:
    """Test clients API edge cases."""

    def test_create_client_no_auth(self, client: TestClient):
        """Test creating client without authentication."""
        response = client.post(
            "/api/v1/clients",
            json={"name": "Test Client"},
        )
        assert response.status_code == 403

    def test_create_client_empty_name(self, client: TestClient, auth_headers):
        """Test creating client with empty name."""
        response = client.post(
            "/api/v1/clients",
            json={"name": ""},
            headers=auth_headers,
        )
        assert response.status_code == 422  # Validation error

    def test_get_client_not_found(self, client: TestClient, auth_headers):
        """Test getting non-existent client."""
        response = client.get("/api/v1/clients/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_get_client_other_user(self, client: TestClient, auth_headers_user2, test_client):
        """Test getting client from another user."""
        response = client.get(f"/api/v1/clients/{test_client.id}", headers=auth_headers_user2)
        assert response.status_code == 404

    def test_update_client_not_found(self, client: TestClient, auth_headers):
        """Test updating non-existent client."""
        response = client.patch(
            "/api/v1/clients/99999",
            json={"name": "Updated"},
            headers=auth_headers,
        )
        assert response.status_code == 404

    def test_update_client_other_user(self, client: TestClient, auth_headers_user2, test_client):
        """Test updating client from another user."""
        response = client.patch(
            f"/api/v1/clients/{test_client.id}",
            json={"name": "Updated"},
            headers=auth_headers_user2,
        )
        assert response.status_code == 404

    def test_delete_client_not_found(self, client: TestClient, auth_headers):
        """Test deleting non-existent client."""
        response = client.delete("/api/v1/clients/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_get_client_leads_invalid_client(self, client: TestClient, auth_headers):
        """Test getting leads for invalid client."""
        response = client.get("/api/v1/clients/99999/leads", headers=auth_headers)
        assert response.status_code == 404

    def test_get_client_leads_other_user(self, client: TestClient, auth_headers_user2, test_client):
        """Test getting leads for client from another user."""
        response = client.get(f"/api/v1/clients/{test_client.id}/leads", headers=auth_headers_user2)
        assert response.status_code == 404

    def test_get_clients_pagination(self, client: TestClient, auth_headers):
        """Test getting clients with pagination."""
        response = client.get(
            "/api/v1/clients",
            params={"skip": 0, "limit": 10},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
