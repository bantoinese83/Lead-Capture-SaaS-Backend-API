"""Tests for dashboard API endpoints - golden path and edge cases."""

from fastapi.testclient import TestClient


class TestDashboardGoldenPath:
    """Test dashboard API golden path scenarios."""

    def test_get_statistics_success(self, client: TestClient, auth_headers, test_lead):
        """Test getting statistics successfully."""
        response = client.get("/api/v1/dashboard/statistics", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_leads" in data
        assert "by_status" in data
        assert "top_clients" in data
        assert isinstance(data["total_leads"], int)
        assert isinstance(data["by_status"], dict)
        assert isinstance(data["top_clients"], list)

    def test_get_statistics_with_date_range(self, client: TestClient, auth_headers, test_lead):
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
        data = response.json()
        assert "total_leads" in data


class TestDashboardEdgeCases:
    """Test dashboard API edge cases."""

    def test_get_statistics_no_auth(self, client: TestClient):
        """Test getting statistics without authentication."""
        response = client.get("/api/v1/dashboard/statistics")
        assert response.status_code == 403

    def test_get_statistics_invalid_date_range(self, client: TestClient, auth_headers):
        """Test getting statistics with invalid date range."""
        response = client.get(
            "/api/v1/dashboard/statistics",
            params={
                "start_date": "2024-12-31",
                "end_date": "2024-01-01",
            },
            headers=auth_headers,
        )
        assert response.status_code == 400

    def test_get_statistics_empty_result(self, client: TestClient, auth_headers_user2):
        """Test getting statistics for user with no leads."""
        response = client.get("/api/v1/dashboard/statistics", headers=auth_headers_user2)
        assert response.status_code == 200
        data = response.json()
        assert data["total_leads"] == 0
        assert data["by_status"] == {}
        assert data["top_clients"] == []
