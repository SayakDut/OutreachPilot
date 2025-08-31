"""Simple configuration for OutreachPilot API without pydantic-settings dependency."""

import os
from typing import Optional, List

class Settings:
    """Simple settings class that reads from environment variables."""
    
    def __init__(self):
        # Load .env file if it exists
        self._load_env_file()
        
        # Database
        self.database_url = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/outreachpilot")
        
        # Security - NO DEFAULT VALUES FOR SENSITIVE DATA
        self.secret_key = os.getenv("SECRET_KEY")
        self.admin_pass = os.getenv("ADMIN_PASS")

        # OpenRouter Configuration - NO DEFAULT API KEYS
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        self.openrouter_base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        self.openrouter_model = os.getenv("OPENROUTER_MODEL", "mistralai/mistral-7b-instruct:free")
        self.openrouter_fallback_model = os.getenv("OPENROUTER_FALLBACK_MODEL", "mistralai/mistral-7b-instruct:free")

        # Email providers - NO DEFAULT API KEYS
        self.resend_api_key = os.getenv("RESEND_API_KEY")
        self.sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
        self.from_email = os.getenv("FROM_EMAIL", "OutreachPilot <noreply@yourdomain.com>")

        # Demo mode settings
        self.demo_mode = os.getenv("DEMO_MODE", "true").lower() == "true"
        self.demo_email = os.getenv("DEMO_EMAIL")
        
        # Public URLs
        self.public_base_url = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000")
        self.cors_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    def _load_env_file(self):
        """Load environment variables from .env file if it exists."""
        try:
            env_path = os.path.join(os.path.dirname(__file__), '.env')
            if os.path.exists(env_path):
                with open(env_path, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            key = key.strip()
                            value = value.strip().strip('"').strip("'")
                            os.environ[key] = value
        except Exception as e:
            print(f"Warning: Could not load .env file: {e}")

# Create settings instance
settings = Settings()

def print_environment_checklist():
    """Print environment validation checklist."""
    print("\n🔍 Environment Validation Checklist")
    print("=" * 50)
    
    validation_errors = []
    
    # Check required variables - ALL MUST BE SET IN ENVIRONMENT
    required_vars = [
        ("DATABASE_URL", settings.database_url),
        ("SECRET_KEY", settings.secret_key),
        ("ADMIN_PASS", settings.admin_pass),
        ("OPENROUTER_API_KEY", settings.openrouter_api_key),
        ("FROM_EMAIL", settings.from_email),
        ("PUBLIC_BASE_URL", settings.public_base_url),
    ]

    for var_name, var_value in required_vars:
        if not var_value or var_value.strip() == "":
            validation_errors.append(f"❌ {var_name} is required but not set in environment variables")
            print(f"❌ {var_name}: NOT SET - Please add to .env file")
        else:
            print(f"✅ {var_name}: configured")

    # Validate secret key length
    if settings.secret_key and len(settings.secret_key) < 32:
        validation_errors.append("❌ SECRET_KEY should be at least 32 characters long for security")
        print(f"⚠️  SECRET_KEY: Too short (minimum 32 characters required)")
    
    # Check email provider configuration
    has_resend = settings.resend_api_key and settings.resend_api_key.strip()
    has_sendgrid = settings.sendgrid_api_key and settings.sendgrid_api_key.strip()
    
    if has_resend:
        print("✅ RESEND_API_KEY: configured")
    if has_sendgrid:
        print("✅ SENDGRID_API_KEY: configured")
    
    if not has_resend and not has_sendgrid:
        print("⚠️  No email providers configured (will use demo mode)")
    
    # Validate database URL format
    if settings.database_url and not settings.database_url.startswith(("postgresql://", "postgresql+psycopg://")):
        validation_errors.append(
            "❌ DATABASE_URL must start with 'postgresql://' or 'postgresql+psycopg://'"
        )
    
    # Print validation results
    if validation_errors:
        print(f"\n❌ Configuration Issues Found:")
        for error in validation_errors:
            print(f"  {error}")
        print(f"\n💡 Please check your .env file and environment variables.")
        return False
    else:
        print(f"\n✅ All required configuration is valid!")
    
    # Print configuration summary
    print(f"\n📋 Configuration Summary:")
    print(f"  Database: {settings.database_url.split('@')[-1] if '@' in settings.database_url else 'configured'}")
    print(f"  OpenRouter Model: {settings.openrouter_model}")
    print(f"  Fallback Model: {settings.openrouter_fallback_model}")
    
    # Email providers
    email_providers = []
    if settings.resend_api_key:
        email_providers.append("Resend")
    if settings.sendgrid_api_key:
        email_providers.append("SendGrid")
    
    if email_providers:
        print(f"  Email Providers: {', '.join(email_providers)}")
    else:
        print(f"  Email Providers: Demo mode (no real emails)")
    
    print(f"  From Email: {settings.from_email}")
    print(f"  Public URL: {settings.public_base_url}")
    print(f"  CORS Origins: {', '.join(settings.cors_origins)}")
    
    return True
