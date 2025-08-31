"""Tests for leads endpoints."""

import pytest
import io
from uuid import uuid4


class TestLeads:
    """Test lead CRUD operations."""
    
    def test_create_lead(self, client, admin_headers, sample_lead_data):
        """Test creating a new lead."""
        response = client.post(
            "/api/leads",
            json=sample_lead_data,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == sample_lead_data["email"]
        assert data["company"] == sample_lead_data["company"]
        assert data["industry"] == sample_lead_data["industry"]
        assert data["company_size"] == sample_lead_data["company_size"]
        assert data["pain_point"] == sample_lead_data["pain_point"]
        assert "id" in data
    
    def test_create_lead_duplicate_email(self, client, admin_headers, sample_lead_data):
        """Test creating lead with duplicate email fails."""
        # Create first lead
        response1 = client.post(
            "/api/leads",
            json=sample_lead_data,
            headers=admin_headers
        )
        assert response1.status_code == 200
        
        # Try to create duplicate
        response2 = client.post(
            "/api/leads",
            json=sample_lead_data,
            headers=admin_headers
        )
        assert response2.status_code == 400
        assert "already exists" in response2.json()["detail"]
    
    def test_create_lead_invalid_email(self, client, admin_headers):
        """Test creating lead with invalid email fails."""
        invalid_data = {
            "email": "invalid-email",
            "company": "Test Company"
        }
        
        response = client.post(
            "/api/leads",
            json=invalid_data,
            headers=admin_headers
        )
        assert response.status_code == 422
    
    def test_list_leads(self, client, admin_headers, sample_lead_data):
        """Test listing leads."""
        # Create a lead first
        create_response = client.post(
            "/api/leads",
            json=sample_lead_data,
            headers=admin_headers
        )
        assert create_response.status_code == 200
        
        # List leads
        response = client.get("/api/leads", headers=admin_headers)
        assert response.status_code == 200
        
        leads = response.json()
        assert isinstance(leads, list)
        assert len(leads) >= 1
        assert leads[0]["email"] == sample_lead_data["email"]
    
    def test_list_leads_pagination(self, client, admin_headers):
        """Test leads pagination."""
        response = client.get(
            "/api/leads?limit=10&offset=0",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        leads = response.json()
        assert isinstance(leads, list)
        assert len(leads) <= 10
    
    def test_get_lead(self, client, admin_headers, sample_lead_data):
        """Test getting a specific lead."""
        # Create a lead first
        create_response = client.post(
            "/api/leads",
            json=sample_lead_data,
            headers=admin_headers
        )
        lead_id = create_response.json()["id"]
        
        # Get the lead
        response = client.get(f"/api/leads/{lead_id}", headers=admin_headers)
        assert response.status_code == 200
        
        lead = response.json()
        assert lead["id"] == lead_id
        assert lead["email"] == sample_lead_data["email"]
    
    def test_get_nonexistent_lead(self, client, admin_headers):
        """Test getting a non-existent lead."""
        fake_id = str(uuid4())
        response = client.get(f"/api/leads/{fake_id}", headers=admin_headers)
        assert response.status_code == 404
    
    def test_delete_lead(self, client, admin_headers, sample_lead_data):
        """Test deleting a lead."""
        # Create a lead first
        create_response = client.post(
            "/api/leads",
            json=sample_lead_data,
            headers=admin_headers
        )
        lead_id = create_response.json()["id"]
        
        # Delete the lead
        response = client.delete(f"/api/leads/{lead_id}", headers=admin_headers)
        assert response.status_code == 200
        
        # Verify it's deleted
        get_response = client.get(f"/api/leads/{lead_id}", headers=admin_headers)
        assert get_response.status_code == 404
    
    def test_upload_leads_csv(self, client, admin_headers, sample_csv_content):
        """Test uploading leads via CSV."""
        files = {
            "file": ("test_leads.csv", io.StringIO(sample_csv_content), "text/csv")
        }
        
        response = client.post(
            "/api/leads/upload",
            files=files,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "inserted" in result
        assert "skipped" in result
        assert "errors" in result
        assert result["inserted"] > 0
    
    def test_upload_leads_invalid_csv(self, client, admin_headers, invalid_csv_content):
        """Test uploading invalid CSV."""
        files = {
            "file": ("invalid_leads.csv", io.StringIO(invalid_csv_content), "text/csv")
        }
        
        response = client.post(
            "/api/leads/upload",
            files=files,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert result["skipped"] > 0
        assert len(result["errors"]) > 0
    
    def test_upload_non_csv_file(self, client, admin_headers):
        """Test uploading non-CSV file fails."""
        files = {
            "file": ("test.txt", io.StringIO("not a csv"), "text/plain")
        }
        
        response = client.post(
            "/api/leads/upload",
            files=files,
            headers=admin_headers
        )
        
        assert response.status_code == 400
        assert "must be a CSV" in response.json()["detail"]
    
    def test_upload_csv_missing_headers(self, client, admin_headers):
        """Test uploading CSV with missing required headers."""
        csv_content = "name,company\nJohn Doe,Acme Corp"
        files = {
            "file": ("bad_headers.csv", io.StringIO(csv_content), "text/csv")
        }
        
        response = client.post(
            "/api/leads/upload",
            files=files,
            headers=admin_headers
        )
        
        assert response.status_code == 400
        assert "Missing required headers" in response.json()["detail"]
    
    def test_get_leads_summary(self, client, admin_headers, sample_lead_data):
        """Test getting leads summary statistics."""
        # Create a lead first
        client.post(
            "/api/leads",
            json=sample_lead_data,
            headers=admin_headers
        )
        
        response = client.get("/api/leads/stats/summary", headers=admin_headers)
        assert response.status_code == 200
        
        summary = response.json()
        assert "total_leads" in summary
        assert "by_industry" in summary
        assert "by_size" in summary
        assert isinstance(summary["by_industry"], list)
        assert isinstance(summary["by_size"], list)
        assert summary["total_leads"] >= 1
    
    def test_leads_without_auth(self, client, sample_lead_data):
        """Test that lead operations require authentication."""
        # Test create
        response = client.post("/api/leads", json=sample_lead_data)
        assert response.status_code == 401
        
        # Test list
        response = client.get("/api/leads")
        assert response.status_code == 401
        
        # Test upload
        files = {"file": ("test.csv", io.StringIO("email\ntest@test.com"), "text/csv")}
        response = client.post("/api/leads/upload", files=files)
        assert response.status_code == 401
    
    def test_upload_large_csv(self, client, admin_headers):
        """Test uploading CSV with row limit."""
        # Create CSV with more than 200 rows
        csv_lines = ["email,company,industry,company_size,pain_point"]
        for i in range(250):
            csv_lines.append(f"user{i}@company{i}.com,Company {i},Technology,100,scaling")
        
        csv_content = "\n".join(csv_lines)
        files = {
            "file": ("large_leads.csv", io.StringIO(csv_content), "text/csv")
        }
        
        response = client.post(
            "/api/leads/upload",
            files=files,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        # Should stop at 200 rows
        assert result["inserted"] <= 200
        assert "Row limit exceeded" in str(result["errors"])
    
    def test_create_lead_minimal_data(self, client, admin_headers):
        """Test creating lead with only required fields."""
        minimal_data = {"email": "minimal@test.com"}
        
        response = client.post(
            "/api/leads",
            json=minimal_data,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == minimal_data["email"]
        assert data["company"] is None
        assert data["industry"] is None
        assert data["company_size"] is None
        assert data["pain_point"] is None
