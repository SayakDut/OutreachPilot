"""Tests for tracking endpoints."""

import pytest
from uuid import uuid4


class TestTracking:
    """Test email tracking functionality."""
    
    def test_track_open_valid_params(self, client, test_db, sample_lead_data, sample_campaign_data):
        """Test tracking email open with valid parameters."""
        # Create lead and campaign with variant
        from models import Lead, Campaign, Variant
        
        lead = Lead(**sample_lead_data)
        test_db.add(lead)
        
        campaign = Campaign(**sample_campaign_data)
        test_db.add(campaign)
        test_db.commit()
        
        variant = Variant(
            campaign_id=campaign.id,
            segment="Test Segment",
            subject="Test Subject",
            body="Test Body",
            model="test-model",
            prompt_hash="test-hash"
        )
        test_db.add(variant)
        test_db.commit()
        
        # Track open
        response = client.get(f"/track/open?lead_id={lead.id}&variant_id={variant.id}")
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"
        assert "no-cache" in response.headers.get("cache-control", "")
        
        # Verify event was logged
        from models import Event
        event = test_db.query(Event).filter(
            Event.lead_id == lead.id,
            Event.variant_id == variant.id,
            Event.type == "open"
        ).first()
        assert event is not None
    
    def test_track_open_invalid_params(self, client):
        """Test tracking open with invalid parameters."""
        response = client.get("/track/open?lead_id=invalid&variant_id=invalid")
        
        # Should still return pixel even with invalid params
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"
    
    def test_track_open_missing_params(self, client):
        """Test tracking open with missing parameters."""
        response = client.get("/track/open")
        
        # Should still return pixel
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"
    
    def test_track_click_valid_params(self, client, test_db, sample_lead_data, sample_campaign_data):
        """Test tracking email click with valid parameters."""
        # Create lead and campaign with variant
        from models import Lead, Campaign, Variant
        
        lead = Lead(**sample_lead_data)
        test_db.add(lead)
        
        campaign = Campaign(**sample_campaign_data)
        test_db.add(campaign)
        test_db.commit()
        
        variant = Variant(
            campaign_id=campaign.id,
            segment="Test Segment",
            subject="Test Subject",
            body="Test Body",
            model="test-model",
            prompt_hash="test-hash"
        )
        test_db.add(variant)
        test_db.commit()
        
        target_url = "https://example.com/landing"
        
        # Track click
        response = client.get(
            f"/track/click?lead_id={lead.id}&variant_id={variant.id}&url={target_url}",
            follow_redirects=False
        )
        
        assert response.status_code == 302
        assert response.headers["location"] == target_url
        
        # Verify event was logged
        from models import Event
        event = test_db.query(Event).filter(
            Event.lead_id == lead.id,
            Event.variant_id == variant.id,
            Event.type == "click"
        ).first()
        assert event is not None
        assert event.extra["target_url"] == target_url
    
    def test_track_click_encoded_url(self, client, test_db, sample_lead_data, sample_campaign_data):
        """Test tracking click with URL-encoded target."""
        from models import Lead, Campaign, Variant
        from urllib.parse import quote
        
        lead = Lead(**sample_lead_data)
        test_db.add(lead)
        
        campaign = Campaign(**sample_campaign_data)
        test_db.add(campaign)
        test_db.commit()
        
        variant = Variant(
            campaign_id=campaign.id,
            segment="Test Segment",
            subject="Test Subject",
            body="Test Body",
            model="test-model",
            prompt_hash="test-hash"
        )
        test_db.add(variant)
        test_db.commit()
        
        target_url = "https://example.com/landing?param=value&other=test"
        encoded_url = quote(target_url, safe='')
        
        # Track click
        response = client.get(
            f"/track/click?lead_id={lead.id}&variant_id={variant.id}&url={encoded_url}",
            follow_redirects=False
        )
        
        assert response.status_code == 302
        assert response.headers["location"] == target_url
    
    def test_track_click_invalid_params(self, client):
        """Test tracking click with invalid parameters."""
        response = client.get(
            "/track/click?lead_id=invalid&variant_id=invalid&url=https://example.com",
            follow_redirects=False
        )
        
        # Should still redirect to target URL if it's valid
        assert response.status_code == 302
        assert response.headers["location"] == "https://example.com"
    
    def test_track_click_invalid_url(self, client):
        """Test tracking click with invalid URL."""
        fake_lead_id = str(uuid4())
        fake_variant_id = str(uuid4())
        
        response = client.get(
            f"/track/click?lead_id={fake_lead_id}&variant_id={fake_variant_id}&url=invalid-url"
        )
        
        assert response.status_code == 400
    
    def test_unsubscribe_valid_lead(self, client, test_db, sample_lead_data):
        """Test unsubscribe with valid lead ID."""
        from models import Lead
        
        lead = Lead(**sample_lead_data)
        test_db.add(lead)
        test_db.commit()
        
        response = client.get(f"/unsubscribe?lead_id={lead.id}")
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/html; charset=utf-8"
        assert "Successfully Unsubscribed" in response.text
    
    def test_unsubscribe_invalid_lead(self, client):
        """Test unsubscribe with invalid lead ID."""
        response = client.get("/unsubscribe?lead_id=invalid")
        
        assert response.status_code == 400
    
    def test_unsubscribe_missing_lead(self, client):
        """Test unsubscribe with missing lead ID."""
        fake_id = str(uuid4())
        response = client.get(f"/unsubscribe?lead_id={fake_id}")
        
        # Should still show unsubscribe page even if lead doesn't exist
        assert response.status_code == 200
        assert "Successfully Unsubscribed" in response.text
    
    def test_duplicate_open_tracking(self, client, test_db, sample_lead_data, sample_campaign_data):
        """Test that duplicate opens within 5 minutes are ignored."""
        from models import Lead, Campaign, Variant, Event
        
        lead = Lead(**sample_lead_data)
        test_db.add(lead)
        
        campaign = Campaign(**sample_campaign_data)
        test_db.add(campaign)
        test_db.commit()
        
        variant = Variant(
            campaign_id=campaign.id,
            segment="Test Segment",
            subject="Test Subject",
            body="Test Body",
            model="test-model",
            prompt_hash="test-hash"
        )
        test_db.add(variant)
        test_db.commit()
        
        # Track first open
        response1 = client.get(f"/track/open?lead_id={lead.id}&variant_id={variant.id}")
        assert response1.status_code == 200
        
        # Track second open immediately
        response2 = client.get(f"/track/open?lead_id={lead.id}&variant_id={variant.id}")
        assert response2.status_code == 200
        
        # Should only have one event (duplicate ignored)
        events = test_db.query(Event).filter(
            Event.lead_id == lead.id,
            Event.variant_id == variant.id,
            Event.type == "open"
        ).all()
        assert len(events) == 1
    
    def test_tracking_pixel_headers(self, client):
        """Test that tracking pixel has correct cache headers."""
        fake_lead_id = str(uuid4())
        fake_variant_id = str(uuid4())
        
        response = client.get(f"/track/open?lead_id={fake_lead_id}&variant_id={fake_variant_id}")
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"
        assert "no-cache" in response.headers.get("cache-control", "")
        assert "no-store" in response.headers.get("cache-control", "")
        assert "must-revalidate" in response.headers.get("cache-control", "")
        assert response.headers.get("pragma") == "no-cache"
        assert response.headers.get("expires") == "0"
    
    def test_tracking_service_methods(self):
        """Test tracking service utility methods."""
        from tracking import tracking_service
        from uuid import uuid4
        
        lead_id = uuid4()
        variant_id = uuid4()
        base_url = "https://example.com"
        target_url = "https://landing.com"
        
        # Test pixel URL generation
        pixel_url = tracking_service.generate_tracking_pixel_url(lead_id, variant_id, base_url)
        assert f"lead_id={lead_id}" in pixel_url
        assert f"variant_id={variant_id}" in pixel_url
        assert pixel_url.startswith(f"{base_url}/track/open")
        
        # Test click URL generation
        click_url = tracking_service.generate_click_tracking_url(lead_id, variant_id, target_url, base_url)
        assert f"lead_id={lead_id}" in click_url
        assert f"variant_id={variant_id}" in click_url
        assert target_url in click_url
        assert click_url.startswith(f"{base_url}/track/click")
        
        # Test pixel response
        pixel_data, headers = tracking_service.get_tracking_pixel_response()
        assert isinstance(pixel_data, bytes)
        assert headers["Content-Type"] == "image/png"
        assert "no-cache" in headers["Cache-Control"]
