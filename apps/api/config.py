"""Configuration and environment validation for OutreachPilot API."""

import os
from typing import Optional, List

# Simple configuration class without pydantic-settings dependency
class Settings:
    """Application settings with environment validation."""
    
    # Database
    database_url: str = Field(..., description="PostgreSQL database URL")
    
    # Security
    secret_key: str = Field(..., description="Secret key for JWT tokens")
    admin_pass: str = Field(..., description="Admin password for authentication")
    
    # OpenRouter
    openrouter_api_key: str = Field(..., description="OpenRouter API key")
    openrouter_base_url: str = Field(
        default="https://openrouter.ai/api/v1",
        description="OpenRouter base URL"
    )
    openrouter_model: str = Field(
        default="meta-llama/llama-3.1-8b-instruct:free",
        description="Primary OpenRouter model"
    )
    openrouter_fallback_model: str = Field(
        default="mistralai/mistral-7b-instruct:free",
        description="Fallback OpenRouter model"
    )
    
    # Email providers
    resend_api_key: Optional[str] = Field(default=None, description="Resend API key")
    sendgrid_api_key: Optional[str] = Field(default=None, description="SendGrid API key")
    from_email: str = Field(
        default="OutreachPilot <noreply@yourdomain.com>",
        description="From email address"
    )
    
    # Public URLs
    public_base_url: str = Field(
        default="http://localhost:8000",
        description="Public base URL for tracking links"
    )
    next_public_api_base_url: Optional[str] = Field(
        default=None,
        description="Frontend API base URL (for Next.js)"
    )
    
    # CORS
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:3001"],
        description="Allowed CORS origins"
    )

    # Development settings (optional)
    node_env: Optional[str] = Field(default="development", description="Node environment")
    environment: Optional[str] = Field(default="development", description="Application environment")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


def validate_environment() -> tuple[Settings, list[str]]:
    """
    Validate environment configuration and return settings with validation results.
    
    Returns:
        Tuple of (settings, validation_errors)
    """
    validation_errors = []
    
    try:
        settings = Settings()
    except Exception as e:
        return None, [f"Failed to load settings: {str(e)}"]
    
    # Check required environment variables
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
            validation_errors.append(f"❌ {var_name} is required but not set")
    
    # Check email provider configuration
    has_resend = settings.resend_api_key and settings.resend_api_key.strip()
    has_sendgrid = settings.sendgrid_api_key and settings.sendgrid_api_key.strip()
    
    if not has_resend and not has_sendgrid:
        validation_errors.append(
            "❌ At least one email provider (RESEND_API_KEY or SENDGRID_API_KEY) must be configured"
        )
    
    # Validate database URL format
    if settings.database_url and not settings.database_url.startswith(("postgresql://", "postgresql+psycopg://")):
        validation_errors.append(
            "❌ DATABASE_URL must start with 'postgresql://' or 'postgresql+psycopg://'"
        )
    
    # Validate secret key length
    if settings.secret_key and len(settings.secret_key) < 32:
        validation_errors.append(
            "❌ SECRET_KEY should be at least 32 characters long for security"
        )
    
    return settings, validation_errors


def print_environment_checklist() -> bool:
    """
    Print environment validation checklist.
    
    Returns:
        True if all validations pass, False otherwise
    """
    print("🚀 OutreachPilot API Environment Validation")
    print("=" * 50)
    
    settings, errors = validate_environment()
    
    if errors:
        print("\n❌ Environment validation failed:")
        for error in errors:
            print(f"  {error}")
        print("\n💡 Please check your .env file and ensure all required variables are set.")
        return False
    
    print("\n✅ All required environment variables are configured!")
    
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
    print(f"  Email Providers: {', '.join(email_providers)}")
    print(f"  From Email: {settings.from_email}")
    print(f"  Public URL: {settings.public_base_url}")
    print(f"  CORS Origins: {', '.join(settings.cors_origins)}")
    
    return True


# Global settings instance
settings = Settings()
