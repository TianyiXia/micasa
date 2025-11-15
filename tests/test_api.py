"""Tests for API endpoints"""
from uuid import UUID
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)


class TestHealthEndpoint:
    """Test cases for health check endpoint"""

    def test_health_check(self, client):
        """Test health check returns 200 and correct response"""
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestRootEndpoint:
    """Test cases for root endpoint"""

    def test_root_returns_200(self, client):
        """Test root endpoint returns 200"""
        response = client.get("/")

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/html; charset=utf-8"

    def test_root_contains_home_content(self, client):
        """Test root endpoint contains expected content"""
        response = client.get("/")
        html = response.text

        assert "Micasa" in html
        assert "Welcome to Micasa" in html
        assert "Sample Listings" in html

    def test_root_contains_sample_listing_links(self, client):
        """Test root endpoint contains links to sample listings"""
        response = client.get("/")
        html = response.text

        assert "123e4567-e89b-12d3-a456-426614174000" in html
        assert "123e4567-e89b-12d3-a456-426614174001" in html
        assert "123 Main Street" in html
        assert "456 Oak Avenue" in html


class TestListingDetailEndpoint:
    """Test cases for listing detail endpoint"""

    def test_get_existing_listing_first(self, client):
        """Test getting first listing detail page"""
        listing_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/listings/{listing_id}")

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/html; charset=utf-8"

    def test_get_existing_listing_second(self, client):
        """Test getting second listing detail page"""
        listing_id = "123e4567-e89b-12d3-a456-426614174001"
        response = client.get(f"/listings/{listing_id}")

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/html; charset=utf-8"

    def test_listing_detail_contains_address(self, client):
        """Test listing detail contains address"""
        listing_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/listings/{listing_id}")
        html = response.text

        assert "123 Main Street, San Francisco, CA 94102" in html

    def test_listing_detail_contains_stats(self, client):
        """Test listing detail contains property stats"""
        listing_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/listings/{listing_id}")
        html = response.text

        # Check for bedroom/bathroom info
        assert "3" in html  # bedrooms
        assert "2.5" in html  # bathrooms

        # Check for square footage (formatted with comma)
        assert "1,850" in html

        # Check for lot size (formatted with comma)
        assert "5,000" in html

    def test_listing_detail_contains_status(self, client):
        """Test listing detail contains status"""
        listing_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/listings/{listing_id}")
        html = response.text

        assert "Active" in html

    def test_listing_detail_pending_status(self, client):
        """Test listing with pending status"""
        listing_id = "123e4567-e89b-12d3-a456-426614174001"
        response = client.get(f"/listings/{listing_id}")
        html = response.text

        assert "Pending" in html

    def test_get_nonexistent_listing_returns_404(self, client):
        """Test getting a nonexistent listing returns 404"""
        nonexistent_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/listings/{nonexistent_id}")

        assert response.status_code == 404
        assert "Listing not found" in response.json()["detail"]

    def test_invalid_uuid_returns_422(self, client):
        """Test invalid UUID format returns 422"""
        invalid_id = "not-a-uuid"
        response = client.get(f"/listings/{invalid_id}")

        assert response.status_code == 422

    def test_listing_detail_has_back_link(self, client):
        """Test listing detail has link back to home"""
        listing_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/listings/{listing_id}")
        html = response.text

        assert "Back to Home" in html
        assert 'href="/"' in html

    def test_listing_detail_contains_htmx_script(self, client):
        """Test listing detail includes HTMX library"""
        listing_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/listings/{listing_id}")
        html = response.text

        assert "htmx.org" in html

    def test_listing_detail_has_proper_html_structure(self, client):
        """Test listing detail has proper HTML structure"""
        listing_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/listings/{listing_id}")
        html = response.text

        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "</html>" in html
        assert "<head>" in html
        assert "<body>" in html

    def test_listing_detail_includes_stylesheet(self, client):
        """Test listing detail includes CSS stylesheet"""
        listing_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/listings/{listing_id}")
        html = response.text

        assert "/static/css/style.css" in html


class TestStaticFiles:
    """Test cases for static file serving"""

    def test_css_file_accessible(self, client):
        """Test that CSS file is accessible"""
        response = client.get("/static/css/style.css")

        assert response.status_code == 200
        # CSS files should have text/css content type
        assert "text/css" in response.headers["content-type"]

    def test_css_file_contains_styles(self, client):
        """Test that CSS file contains expected styles"""
        response = client.get("/static/css/style.css")
        css = response.text

        assert "listing-detail" in css
        assert "stat-card" in css
        assert "container" in css
