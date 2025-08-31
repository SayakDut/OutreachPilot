"""Test script to debug variant generation endpoint."""

import asyncio
import httpx
import json

async def test_variant_generation():
    """Test the variant generation endpoint directly."""
    
    # First create a campaign
    campaign_data = {
        "name": "Test Campaign",
        "brief": "We help B2B companies automate their email outreach with AI-powered personalization."
    }
    
    headers = {
        "x-admin-pass": "dev-admin-pass",
        "Content-Type": "application/json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            # Create campaign
            print("Creating campaign...")
            response = await client.post(
                "http://localhost:8000/api/campaigns",
                headers=headers,
                json=campaign_data
            )
            
            print(f"Campaign creation status: {response.status_code}")
            print(f"Campaign response: {response.text}")
            
            if response.status_code != 200:
                print("Failed to create campaign")
                return
            
            campaign = response.json()
            campaign_id = campaign["id"]
            print(f"Created campaign ID: {campaign_id}")
            
            # Generate variants
            variant_data = {
                "segments": ["Technology", "Healthcare"],
                "variants_per_segment": 2
            }
            
            print("Generating variants...")
            response = await client.post(
                f"http://localhost:8000/api/campaigns/{campaign_id}/generate",
                headers=headers,
                json=variant_data
            )
            
            print(f"Variant generation status: {response.status_code}")
            print(f"Variant response: {response.text}")
            
            if response.status_code == 200:
                variants = response.json()
                print(f"Success! Generated {len(variants)} variants")
                for i, variant in enumerate(variants):
                    print(f"Variant {i+1}: {variant['segment']} - {variant['subject']}")
            else:
                print(f"Failed to generate variants: {response.status_code}")
                
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test_variant_generation())
