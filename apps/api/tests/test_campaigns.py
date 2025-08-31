"""Tests for campaign endpoints."""

import pytest
from uuid import uuid4


class TestCampaigns:
    """Test campaign CRUD operations."""
    
    def test_create_campaign(self, client, admin_headers, sample_campaign_data):
        """Test creating a new campaign."""
        response = client.post(
            "/api/campaigns",
            json=sample_campaign_data,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == sample_campaign_data["name"]
        assert data["brief"] == sample_campaign_data["brief"]
        assert "id" in data
        assert "created_at" in data
    
    def test_create_campaign_without_auth(self, client, sample_campaign_data):
        """Test creating campaign without authentication fails."""
        response = client.post("/api/campaigns", json=sample_campaign_data)
        assert response.status_code == 401
    
    def test_create_campaign_invalid_data(self, client, admin_headers):
        """Test creating campaign with invalid data."""
        response = client.post(
            "/api/campaigns",
            json={"name": ""},  # Missing brief, empty name
            headers=admin_headers
        )
        assert response.status_code == 422
    
    def test_list_campaigns(self, client, admin_headers, sample_campaign_data):
        """Test listing campaigns."""
        # Create a campaign first
        create_response = client.post(
            "/api/campaigns",
            json=sample_campaign_data,
            headers=admin_headers
        )
        assert create_response.status_code == 200
        
        # List campaigns
        response = client.get("/api/campaigns", headers=admin_headers)
        assert response.status_code == 200
        
        campaigns = response.json()
        assert isinstance(campaigns, list)
        assert len(campaigns) >= 1
        assert campaigns[0]["name"] == sample_campaign_data["name"]
    
    def test_get_campaign(self, client, admin_headers, sample_campaign_data):
        """Test getting a specific campaign."""
        # Create a campaign first
        create_response = client.post(
            "/api/campaigns",
            json=sample_campaign_data,
            headers=admin_headers
        )
        campaign_id = create_response.json()["id"]
        
        # Get the campaign
        response = client.get(f"/api/campaigns/{campaign_id}", headers=admin_headers)
        assert response.status_code == 200
        
        campaign = response.json()
        assert campaign["id"] == campaign_id
        assert campaign["name"] == sample_campaign_data["name"]
    
    def test_get_nonexistent_campaign(self, client, admin_headers):
        """Test getting a non-existent campaign."""
        fake_id = str(uuid4())
        response = client.get(f"/api/campaigns/{fake_id}", headers=admin_headers)
        assert response.status_code == 404
    
    def test_generate_variants(self, client, admin_headers, sample_campaign_data, sample_variant_data):
        """Test generating variants for a campaign."""
        # Create a campaign first
        create_response = client.post(
            "/api/campaigns",
            json=sample_campaign_data,
            headers=admin_headers
        )
        campaign_id = create_response.json()["id"]
        
        # Generate variants
        response = client.post(
            f"/api/campaigns/{campaign_id}/generate",
            json=sample_variant_data,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        variants = response.json()
        assert isinstance(variants, list)
        
        # Should have 2 segments * 2 variants per segment = 4 variants
        expected_count = len(sample_variant_data["segments"]) * sample_variant_data["variants_per_segment"]
        assert len(variants) == expected_count
        
        # Check variant structure
        for variant in variants:
            assert "id" in variant
            assert "campaign_id" in variant
            assert "segment" in variant
            assert "subject" in variant
            assert "body" in variant
            assert "model" in variant
            assert variant["campaign_id"] == campaign_id
    
    def test_generate_variants_invalid_campaign(self, client, admin_headers, sample_variant_data):
        """Test generating variants for non-existent campaign."""
        fake_id = str(uuid4())
        response = client.post(
            f"/api/campaigns/{fake_id}/generate",
            json=sample_variant_data,
            headers=admin_headers
        )
        assert response.status_code == 404
    
    def test_get_campaign_variants(self, client, admin_headers, sample_campaign_data, sample_variant_data):
        """Test getting variants for a campaign."""
        # Create campaign and generate variants
        create_response = client.post(
            "/api/campaigns",
            json=sample_campaign_data,
            headers=admin_headers
        )
        campaign_id = create_response.json()["id"]
        
        client.post(
            f"/api/campaigns/{campaign_id}/generate",
            json=sample_variant_data,
            headers=admin_headers
        )
        
        # Get variants
        response = client.get(f"/api/campaigns/{campaign_id}/variants", headers=admin_headers)
        assert response.status_code == 200
        
        variants = response.json()
        assert isinstance(variants, list)
        assert len(variants) > 0
    
    def test_send_campaign(self, client, admin_headers, sample_campaign_data, sample_variant_data, sample_send_request, sample_lead_data):
        """Test sending a campaign."""
        # Create campaign and generate variants
        create_response = client.post(
            "/api/campaigns",
            json=sample_campaign_data,
            headers=admin_headers
        )
        campaign_id = create_response.json()["id"]
        
        client.post(
            f"/api/campaigns/{campaign_id}/generate",
            json=sample_variant_data,
            headers=admin_headers
        )
        
        # Create a lead
        client.post("/api/leads", json=sample_lead_data, headers=admin_headers)
        
        # Send campaign
        response = client.post(
            f"/api/campaigns/{campaign_id}/send",
            json=sample_send_request,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "queued" in result
        assert "provider" in result
        assert result["queued"] >= 0
    
    def test_send_campaign_no_variants(self, client, admin_headers, sample_campaign_data, sample_send_request):
        """Test sending campaign with no variants fails."""
        # Create campaign without variants
        create_response = client.post(
            "/api/campaigns",
            json=sample_campaign_data,
            headers=admin_headers
        )
        campaign_id = create_response.json()["id"]
        
        # Try to send
        response = client.post(
            f"/api/campaigns/{campaign_id}/send",
            json=sample_send_request,
            headers=admin_headers
        )
        
        assert response.status_code == 400
        assert "No variants found" in response.json()["detail"]
    
    def test_get_campaign_metrics(self, client, admin_headers, sample_campaign_data, sample_variant_data):
        """Test getting campaign metrics."""
        # Create campaign and generate variants
        create_response = client.post(
            "/api/campaigns",
            json=sample_campaign_data,
            headers=admin_headers
        )
        campaign_id = create_response.json()["id"]
        
        client.post(
            f"/api/campaigns/{campaign_id}/generate",
            json=sample_variant_data,
            headers=admin_headers
        )
        
        # Get metrics
        response = client.get(f"/api/campaigns/{campaign_id}/metrics", headers=admin_headers)
        assert response.status_code == 200
        
        metrics = response.json()
        assert "campaign_id" in metrics
        assert "campaign_name" in metrics
        assert "total_sent" in metrics
        assert "total_opens" in metrics
        assert "total_clicks" in metrics
        assert "overall_open_rate" in metrics
        assert "overall_ctr" in metrics
        assert "variants" in metrics
        assert isinstance(metrics["variants"], list)
    
    def test_get_metrics_nonexistent_campaign(self, client, admin_headers):
        """Test getting metrics for non-existent campaign."""
        fake_id = str(uuid4())
        response = client.get(f"/api/campaigns/{fake_id}/metrics", headers=admin_headers)
        assert response.status_code == 404
