"""Test variant generation directly without API calls."""

import asyncio
from openrouter_client import OpenRouterClient

async def test_direct_generation():
    """Test OpenRouter client directly."""
    
    client = OpenRouterClient()
    
    brief = "We help B2B companies automate their email outreach with AI-powered personalization, reducing manual work by 80% and increasing response rates by 3x."
    segments = ["Technology", "Healthcare"]
    
    print("🔍 Testing direct OpenRouter generation...")
    print(f"Brief: {brief}")
    print(f"Segments: {segments}")
    print()
    
    try:
        print("Generating variants...")
        results = await client.generate_variants_batch(brief, segments, 1)
        
        print(f"✅ Generated {len(results)} variants!")
        print()
        
        for i, (segment, variant_data, model_used, prompt_hash) in enumerate(results):
            print(f"Variant {i+1}:")
            print(f"  Segment: {segment}")
            print(f"  Model: {model_used}")
            print(f"  Subject: {variant_data['subject']}")
            print(f"  Body: {variant_data['body_html'][:100]}...")
            print()
            
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_direct_generation())
