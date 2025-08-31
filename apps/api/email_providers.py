"""Email provider integrations for Resend and SendGrid."""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple
import httpx
from config_simple import settings

logger = logging.getLogger(__name__)


class EmailProvider(ABC):
    """Abstract base class for email providers."""
    
    @abstractmethod
    async def send_email(
        self, 
        to_email: str, 
        subject: str, 
        html_content: str, 
        from_email: Optional[str] = None
    ) -> bool:
        """Send an email."""
        pass
    
    @abstractmethod
    def is_configured(self) -> bool:
        """Check if provider is properly configured."""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name."""
        pass


class ResendProvider(EmailProvider):
    """Resend email provider implementation."""
    
    def __init__(self):
        self.api_key = settings.resend_api_key
        self.base_url = "https://api.resend.com"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    @property
    def name(self) -> str:
        return "resend"
    
    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key.strip())
    
    async def send_email(
        self, 
        to_email: str, 
        subject: str, 
        html_content: str, 
        from_email: Optional[str] = None
    ) -> bool:
        """
        Send email via Resend API.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML email content
            from_email: Sender email (defaults to settings.from_email)
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.is_configured():
            logger.error("Resend provider not configured")
            return False
        
        from_email = from_email or settings.from_email
        
        payload = {
            "from": from_email,
            "to": [to_email],
            "subject": subject,
            "html": html_content
        }
        
        max_retries = 3
        base_delay = 1
        
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        f"{self.base_url}/emails",
                        headers=self.headers,
                        json=payload
                    )
                    
                    if response.status_code == 200:
                        logger.info(f"Email sent successfully via Resend to {to_email}")
                        return True
                    elif response.status_code >= 500 and attempt < max_retries - 1:
                        # Server error - retry
                        delay = base_delay * (2 ** attempt)
                        logger.warning(f"Resend server error {response.status_code}, retrying in {delay}s")
                        await asyncio.sleep(delay)
                        continue
                    else:
                        # Client error - don't retry
                        logger.error(f"Resend API error {response.status_code}: {response.text}")
                        return False
                        
            except Exception as e:
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Resend request failed: {e}, retrying in {delay}s")
                    await asyncio.sleep(delay)
                    continue
                else:
                    logger.error(f"Resend send failed after all retries: {e}")
                    return False
        
        return False


class SendGridProvider(EmailProvider):
    """SendGrid email provider implementation."""
    
    def __init__(self):
        self.api_key = settings.sendgrid_api_key
        self.base_url = "https://api.sendgrid.com"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    @property
    def name(self) -> str:
        return "sendgrid"
    
    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key.strip())
    
    async def send_email(
        self, 
        to_email: str, 
        subject: str, 
        html_content: str, 
        from_email: Optional[str] = None
    ) -> bool:
        """
        Send email via SendGrid API.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML email content
            from_email: Sender email (defaults to settings.from_email)
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.is_configured():
            logger.error("SendGrid provider not configured")
            return False
        
        from_email = from_email or settings.from_email
        
        # Parse from_email if it contains name
        if "<" in from_email and ">" in from_email:
            name = from_email.split("<")[0].strip().strip('"')
            email = from_email.split("<")[1].split(">")[0].strip()
            from_obj = {"name": name, "email": email}
        else:
            from_obj = {"email": from_email}
        
        payload = {
            "personalizations": [
                {
                    "to": [{"email": to_email}],
                    "subject": subject
                }
            ],
            "from": from_obj,
            "content": [
                {
                    "type": "text/html",
                    "value": html_content
                }
            ]
        }
        
        max_retries = 3
        base_delay = 1
        
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        f"{self.base_url}/v3/mail/send",
                        headers=self.headers,
                        json=payload
                    )
                    
                    if response.status_code == 202:
                        logger.info(f"Email sent successfully via SendGrid to {to_email}")
                        return True
                    elif response.status_code >= 500 and attempt < max_retries - 1:
                        # Server error - retry
                        delay = base_delay * (2 ** attempt)
                        logger.warning(f"SendGrid server error {response.status_code}, retrying in {delay}s")
                        await asyncio.sleep(delay)
                        continue
                    else:
                        # Client error - don't retry
                        logger.error(f"SendGrid API error {response.status_code}: {response.text}")
                        return False
                        
            except Exception as e:
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"SendGrid request failed: {e}, retrying in {delay}s")
                    await asyncio.sleep(delay)
                    continue
                else:
                    logger.error(f"SendGrid send failed after all retries: {e}")
                    return False
        
        return False


class EmailService:
    """Email service that manages multiple providers."""
    
    def __init__(self):
        self.providers = {
            "resend": ResendProvider(),
            "sendgrid": SendGridProvider()
        }
    
    def get_available_providers(self) -> List[str]:
        """Get list of configured providers."""
        return [name for name, provider in self.providers.items() if provider.is_configured()]
    
    def get_default_provider(self) -> Optional[str]:
        """Get the first available provider."""
        available = self.get_available_providers()
        if "resend" in available:
            return "resend"  # Prefer Resend
        elif available:
            return available[0]
        return None
    
    async def send_email(
        self, 
        to_email: str, 
        subject: str, 
        html_content: str, 
        provider_name: Optional[str] = None,
        from_email: Optional[str] = None
    ) -> Tuple[bool, str]:
        """
        Send email using specified or default provider.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML email content
            provider_name: Specific provider to use (optional)
            from_email: Sender email (optional)
            
        Returns:
            Tuple of (success, provider_used)
        """
        # Determine which provider to use
        if provider_name:
            if provider_name not in self.providers:
                logger.error(f"Unknown provider: {provider_name}")
                return False, ""
            if not self.providers[provider_name].is_configured():
                logger.error(f"Provider {provider_name} not configured")
                return False, ""
            provider = self.providers[provider_name]
        else:
            default_provider_name = self.get_default_provider()
            if not default_provider_name:
                logger.error("No email providers configured")
                return False, ""
            provider = self.providers[default_provider_name]
            provider_name = default_provider_name
        
        # Send email
        success = await provider.send_email(to_email, subject, html_content, from_email)
        return success, provider_name
    
    async def send_bulk_emails(
        self, 
        emails: List[Dict[str, str]], 
        provider_name: Optional[str] = None
    ) -> Tuple[int, int, List[str]]:
        """
        Send multiple emails in bulk.
        
        Args:
            emails: List of email dicts with keys: to_email, subject, html_content
            provider_name: Specific provider to use (optional)
            
        Returns:
            Tuple of (success_count, failure_count, failure_details)
        """
        success_count = 0
        failure_count = 0
        failure_details = []
        
        for email_data in emails:
            try:
                success, used_provider = await self.send_email(
                    email_data["to_email"],
                    email_data["subject"],
                    email_data["html_content"],
                    provider_name
                )
                
                if success:
                    success_count += 1
                else:
                    failure_count += 1
                    failure_details.append(f"Failed to send to {email_data['to_email']}")
                
                # Small delay to avoid overwhelming the provider
                await asyncio.sleep(0.1)
                
            except Exception as e:
                failure_count += 1
                failure_details.append(f"Error sending to {email_data['to_email']}: {str(e)}")
                logger.error(f"Bulk email error: {e}")
        
        return success_count, failure_count, failure_details


# Global email service instance
email_service = EmailService()
