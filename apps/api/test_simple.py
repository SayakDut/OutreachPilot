"""Simple test to check database connection."""

import asyncio
from sqlalchemy import create_engine, text
from config import settings

def test_database():
    """Test database connection."""
    try:
        print(f"Testing database connection to: {settings.database_url}")
        engine = create_engine(settings.database_url)
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Database connection successful!")
            return True
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_openrouter():
    """Test OpenRouter configuration."""
    try:
        print(f"OpenRouter API Key: {settings.openrouter_api_key[:20]}...")
        print(f"OpenRouter Model: {settings.openrouter_model}")
        print(f"OpenRouter Base URL: {settings.openrouter_base_url}")
        print("✅ OpenRouter configuration loaded!")
        return True
    except Exception as e:
        print(f"❌ OpenRouter configuration failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Running diagnostic tests...")
    print()
    
    print("1. Testing OpenRouter configuration...")
    test_openrouter()
    print()
    
    print("2. Testing database connection...")
    test_database()
    print()
    
    print("✅ Diagnostic tests complete!")
