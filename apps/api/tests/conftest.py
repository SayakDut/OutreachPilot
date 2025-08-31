"""Test configuration and fixtures for OutreachPilot API tests."""

import os
import pytest
import tempfile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

# Set test environment
os.environ["DATABASE_URL"] = "sqlite:///test.db"
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"
os.environ["ADMIN_PASS"] = "test-admin-pass"
os.environ["OPENROUTER_API_KEY"] = "test-openrouter-key"
os.environ["FROM_EMAIL"] = "test@example.com"
os.environ["PUBLIC_BASE_URL"] = "http://localhost:8000"

from main import app
from database import get_db
from models import Base


@pytest.fixture(scope="session")
def test_engine():
    """Create test database engine."""
    engine = create_engine(
        "sqlite:///test.db",
        connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_db(test_engine):
    """Create test database session."""
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestingSessionLocal()
    
    # Override the get_db dependency
    def override_get_db():
        try:
            yield session
        finally:
            session.close()
    
    app.dependency_overrides[get_db] = override_get_db
    
    yield session
    
    # Clean up
    session.rollback()
    session.close()
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def client(test_db):
    """Create test client."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def admin_headers():
    """Headers with admin authentication."""
    return {"x-admin-pass": "test-admin-pass"}


@pytest.fixture
def sample_campaign_data():
    """Sample campaign data for testing."""
    return {
        "name": "Test Campaign",
        "brief": "This is a test campaign for B2B outreach targeting technology companies."
    }


@pytest.fixture
def sample_lead_data():
    """Sample lead data for testing."""
    return {
        "email": "test@example.com",
        "company": "Test Company",
        "industry": "Technology",
        "company_size": 100,
        "pain_point": "scaling customer support"
    }


@pytest.fixture
def sample_csv_content():
    """Sample CSV content for testing uploads."""
    return """email,company,industry,company_size,pain_point
john@acme.com,Acme Corp,Technology,150,scaling support
jane@beta.com,Beta Inc,Finance,200,improving efficiency
bob@gamma.io,Gamma LLC,Healthcare,75,reducing costs"""


@pytest.fixture
def invalid_csv_content():
    """Invalid CSV content for testing error handling."""
    return """email,company,industry
invalid-email,Test Company,Technology
,Another Company,Finance
valid@test.com,Valid Company,Technology"""


@pytest.fixture
def mock_openrouter_response():
    """Mock OpenRouter API response."""
    return {
        "choices": [
            {
                "message": {
                    "content": '{"subject": "Test Subject", "body_html": "<p>Test email body with {{COMPANY}} and <a href=\\"{{CTA_URL}}\\">CTA</a></p>"}'
                }
            }
        ]
    }


@pytest.fixture
def sample_variant_data():
    """Sample variant data for testing."""
    return {
        "segments": ["Technology Companies", "Small Businesses"],
        "variants_per_segment": 2
    }


@pytest.fixture
def sample_send_request():
    """Sample send campaign request."""
    return {
        "provider": "resend",
        "target_url": "https://example.com/landing",
        "segment_rules": {
            "industry": ["Technology"],
            "size_min": 50,
            "size_max": 500
        }
    }


@pytest.fixture
def temp_csv_file(sample_csv_content):
    """Create temporary CSV file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(sample_csv_content)
        f.flush()
        yield f.name
    os.unlink(f.name)


# Mock external services
@pytest.fixture(autouse=True)
def mock_external_services(monkeypatch):
    """Mock external services for testing."""
    
    # Mock OpenRouter client
    async def mock_generate_email_variant(self, brief, segment, model=None):
        return {
            "subject": f"Test Subject for {segment}",
            "body_html": f"<p>Test email for {segment} with {{{{COMPANY}}}} and <a href='{{{{CTA_URL}}}}'>CTA</a></p>"
        }, "test-model", "test-hash"
    
    async def mock_generate_variants_batch(self, brief, segments, variants_per_segment=2):
        results = []
        for segment in segments:
            for i in range(variants_per_segment):
                results.append((
                    segment,
                    {
                        "subject": f"Test Subject {i+1} for {segment}",
                        "body_html": f"<p>Test email {i+1} for {segment} with {{{{COMPANY}}}} and <a href='{{{{CTA_URL}}}}'>CTA</a></p>"
                    },
                    "test-model",
                    f"test-hash-{i}"
                ))
        return results
    
    # Mock email service
    async def mock_send_email(self, to_email, subject, html_content, provider_name=None, from_email=None):
        return True, "test-provider"
    
    async def mock_send_bulk_emails(self, emails, provider_name=None):
        return len(emails), 0, []
    
    def mock_get_available_providers(self):
        return ["resend", "sendgrid"]
    
    def mock_get_default_provider(self):
        return "resend"
    
    # Apply mocks
    from openrouter_client import OpenRouterClient
    from email_providers import EmailService
    
    monkeypatch.setattr(OpenRouterClient, "generate_email_variant", mock_generate_email_variant)
    monkeypatch.setattr(OpenRouterClient, "generate_variants_batch", mock_generate_variants_batch)
    monkeypatch.setattr(EmailService, "send_email", mock_send_email)
    monkeypatch.setattr(EmailService, "send_bulk_emails", mock_send_bulk_emails)
    monkeypatch.setattr(EmailService, "get_available_providers", mock_get_available_providers)
    monkeypatch.setattr(EmailService, "get_default_provider", mock_get_default_provider)
