"""OpenRouter client for LLM-powered email variant generation."""

import asyncio
import hashlib
import json
import logging
from typing import Dict, List, Optional, Tuple
import httpx
from config_simple import settings

logger = logging.getLogger(__name__)


class OpenRouterClient:
    """Client for OpenRouter API with retry logic and fallback models."""
    
    def __init__(self):
        self.base_url = settings.openrouter_base_url
        self.api_key = settings.openrouter_api_key
        self.primary_model = settings.openrouter_model
        self.fallback_model = settings.openrouter_fallback_model
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "https://github.com/outreachpilot/outreachpilot",
            "X-Title": "OutreachPilot",
            "Content-Type": "application/json"
        }
    
    async def generate_email_variant(
        self, 
        brief: str, 
        segment: str, 
        model: Optional[str] = None
    ) -> Tuple[Dict[str, str], str, str]:
        """
        Generate email variant for a specific segment.
        
        Args:
            brief: Campaign brief
            segment: Target segment description
            model: Model to use (defaults to primary model)
            
        Returns:
            Tuple of (variant_data, model_used, prompt_hash)
            
        Raises:
            Exception: If generation fails after retries
        """
        model = model or self.primary_model
        prompt = self._build_prompt(brief, segment)
        prompt_hash = self._hash_prompt(prompt)
        
        # Try primary model first
        try:
            variant_data = await self._call_openrouter(prompt, model)
            return variant_data, model, prompt_hash
        except Exception as e:
            logger.warning(f"Primary model {model} failed: {e}")
            
            # Try fallback model if primary fails
            if model != self.fallback_model:
                try:
                    logger.info(f"Trying fallback model: {self.fallback_model}")
                    variant_data = await self._call_openrouter(prompt, self.fallback_model)
                    return variant_data, self.fallback_model, prompt_hash
                except Exception as fallback_error:
                    logger.error(f"Fallback model also failed: {fallback_error}")
                    raise Exception(f"Both models failed. Primary: {e}, Fallback: {fallback_error}")
            else:
                raise e
    
    async def generate_variants_batch(
        self, 
        brief: str, 
        segments: List[str], 
        variants_per_segment: int = 2
    ) -> List[Tuple[str, Dict[str, str], str, str]]:
        """
        Generate multiple variants for multiple segments in batches.
        
        Args:
            brief: Campaign brief
            segments: List of segment descriptions
            variants_per_segment: Number of variants per segment
            
        Returns:
            List of (segment, variant_data, model_used, prompt_hash) tuples
        """
        results = []
        
        # Generate variants for each segment
        for segment in segments:
            segment_results = []
            
            # Generate multiple variants per segment
            for i in range(variants_per_segment):
                try:
                    # Add slight variation to prompt for different variants
                    variant_prompt_suffix = f" (Variant {i+1}: Focus on different angle/tone)"
                    modified_segment = segment + variant_prompt_suffix if i > 0 else segment
                    
                    variant_data, model_used, prompt_hash = await self.generate_email_variant(
                        brief, modified_segment
                    )
                    segment_results.append((segment, variant_data, model_used, prompt_hash))
                    
                    # Rate limiting: small delay between requests
                    if i < variants_per_segment - 1:
                        await asyncio.sleep(0.5)
                        
                except Exception as e:
                    logger.error(f"Failed to generate variant {i+1} for segment '{segment}': {e}")
                    continue
            
            results.extend(segment_results)
            
            # Batch delay to avoid rate limits
            if len(segments) > 1:
                await asyncio.sleep(1)
        
        return results
    
    def _build_prompt(self, brief: str, segment: str) -> str:
        """Build the prompt for email generation."""
        system_prompt = """You are a B2B marketing copy specialist. Output valid minified JSON only.
Return concise high-converting email subject and HTML body tailored to the given segment and campaign brief.
Keep the body 120-180 words. Include exactly one CTA anchor tag using the placeholder {{CTA_URL}}.
Use placeholders {{COMPANY}}, {{INDUSTRY}}, and {{PAIN_POINT}} where appropriate.
Do not include markdown. Return only JSON with keys: subject, body_html."""
        
        user_prompt = f"""Campaign brief:
{brief}

Segment:
{segment}

Lead context schema:
company, industry, company_size, pain_point

Expected JSON:
{{
  "subject": "…",
  "body_html": "<p>… includes {{{{COMPANY}}}} and one <a href=\\"{{{{CTA_URL}}}}\\">CTA</a> …</p>"
}}"""
        
        return f"System: {system_prompt}\n\nUser: {user_prompt}"
    
    def _hash_prompt(self, prompt: str) -> str:
        """Generate hash of prompt for deduplication."""
        return hashlib.sha256(prompt.encode()).hexdigest()[:16]
    
    async def _call_openrouter(self, prompt: str, model: str) -> Dict[str, str]:
        """
        Make API call to OpenRouter with retry logic.
        
        Args:
            prompt: The prompt to send
            model: Model to use
            
        Returns:
            Parsed variant data
            
        Raises:
            Exception: If all retries fail
        """
        messages = [
            {"role": "system", "content": prompt.split("\n\nUser: ")[0].replace("System: ", "")},
            {"role": "user", "content": prompt.split("\n\nUser: ")[1]}
        ]
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        # Retry logic with exponential backoff
        max_retries = 3
        base_delay = 2
        
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=self.headers,
                        json=payload
                    )
                    
                    if response.status_code == 429:
                        # Rate limited - exponential backoff
                        delay = base_delay * (2 ** attempt)
                        logger.warning(f"Rate limited, waiting {delay}s before retry {attempt + 1}")
                        await asyncio.sleep(delay)
                        continue
                    
                    response.raise_for_status()
                    result = response.json()
                    
                    # Extract content from response
                    content = result["choices"][0]["message"]["content"].strip()
                    
                    # Parse JSON response
                    try:
                        variant_data = json.loads(content)
                        
                        # Validate required keys
                        if "subject" not in variant_data or "body_html" not in variant_data:
                            raise ValueError("Missing required keys in response")
                        
                        return variant_data
                        
                    except json.JSONDecodeError:
                        # Try to extract JSON from response if wrapped in text
                        import re
                        json_match = re.search(r'\{.*\}', content, re.DOTALL)
                        if json_match:
                            variant_data = json.loads(json_match.group())
                            if "subject" in variant_data and "body_html" in variant_data:
                                return variant_data
                        
                        if attempt < max_retries - 1:
                            logger.warning(f"Invalid JSON response, retrying: {content}")
                            continue
                        else:
                            raise ValueError(f"Invalid JSON response after all retries: {content}")
            
            except httpx.HTTPStatusError as e:
                if e.response.status_code >= 500 and attempt < max_retries - 1:
                    # Server error - retry with backoff
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Server error {e.response.status_code}, retrying in {delay}s")
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise Exception(f"HTTP error {e.response.status_code}: {e.response.text}")
            
            except Exception as e:
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Request failed: {e}, retrying in {delay}s")
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise e
        
        raise Exception(f"Failed after {max_retries} attempts")


# Global client instance
openrouter_client = OpenRouterClient()
