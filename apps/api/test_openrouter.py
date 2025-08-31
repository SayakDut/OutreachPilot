"""Test script to debug OpenRouter API issues."""

import asyncio
import httpx
import json
from config import settings

async def test_openrouter():
    """Test OpenRouter API directly."""
    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "HTTP-Referer": "https://github.com/outreachpilot/outreachpilot",
        "X-Title": "OutreachPilot",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "mistralai/mistral-7b-instruct:free",
        "messages": [
            {"role": "user", "content": "Hello, this is a test message. Please respond with 'Test successful'."}
        ],
        "max_tokens": 50,
        "temperature": 0.7
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            print(f"Testing OpenRouter API...")
            print(f"Model: {settings.openrouter_model}")
            print(f"API Key: {settings.openrouter_api_key[:20]}...")
            
            response = await client.post(
                f"{settings.openrouter_base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                print(f"Success! Content: {content}")
                return True
            else:
                print(f"Error: {response.status_code} - {response.text}")
                return False
                
    except Exception as e:
        print(f"Exception: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_openrouter())
