"""Email template system for personalization and tracking injection."""

import logging
from typing import Optional
from config_simple import settings
from tracking import tracking_service
from models import Lead, Variant

logger = logging.getLogger(__name__)


class EmailTemplate:
    """Email template renderer with personalization and tracking."""
    
    def __init__(self):
        self.base_template = """<html>
  <body style="font-family:Arial,Helvetica,sans-serif;line-height:1.45;background:#f6f7f9;padding:0;margin:0;">
    <div style="max-width:600px;margin:0 auto;background:#ffffff;padding:16px 20px;">
      <h2 style="margin:0 0 12px 0;font-size:18px;color:#111;">{{SUBJECT}}</h2>
      <div style="font-size:14px;color:#222;">
        {{BODY_HTML}}
      </div>
      <hr style="border:none;border-top:1px solid #eee;margin:16px 0;" />
      <p style="font-size:12px;color:#666;margin:0;">
        Sent via OutreachPilot • <a href="{{UNSUBSCRIBE_URL}}" style="color:#666;">Unsubscribe</a>
      </p>
    </div>
    {{TRACKING_PIXEL}}
  </body>
</html>"""
    
    def render_email(
        self,
        subject: str,
        body_html: str,
        lead: Lead,
        variant: Variant,
        target_url: str = "https://example.com"
    ) -> str:
        """
        Render complete email with personalization and tracking.
        
        Args:
            subject: Email subject line
            body_html: Email body HTML from variant
            lead: Lead data for personalization
            variant: Variant data
            target_url: Target URL for CTA links
            
        Returns:
            Complete rendered HTML email
        """
        try:
            # Generate tracking URLs
            tracking_pixel_url = tracking_service.generate_tracking_pixel_url(
                lead.id, variant.id, settings.public_base_url
            )
            
            click_tracking_url = tracking_service.generate_click_tracking_url(
                lead.id, variant.id, target_url, settings.public_base_url
            )
            
            unsubscribe_url = f"{settings.public_base_url}/unsubscribe?lead_id={lead.id}"
            
            # Personalize the body HTML
            personalized_body = self._personalize_content(body_html, lead, click_tracking_url)
            
            # Create tracking pixel HTML
            tracking_pixel_html = f'<img alt="" width="1" height="1" src="{tracking_pixel_url}" style="display:block;" />'
            
            # Render the complete email
            final_html = self.base_template.replace("{{SUBJECT}}", subject)
            final_html = final_html.replace("{{BODY_HTML}}", personalized_body)
            final_html = final_html.replace("{{UNSUBSCRIBE_URL}}", unsubscribe_url)
            final_html = final_html.replace("{{TRACKING_PIXEL}}", tracking_pixel_html)
            
            return final_html
            
        except Exception as e:
            logger.error(f"Failed to render email template: {e}")
            # Return a basic fallback template
            return self._create_fallback_email(subject, body_html, lead)
    
    def _personalize_content(self, content: str, lead: Lead, cta_url: str) -> str:
        """
        Replace personalization placeholders in content.
        
        Args:
            content: HTML content with placeholders
            lead: Lead data
            cta_url: URL for CTA links
            
        Returns:
            Personalized content
        """
        # Replace lead-specific placeholders
        personalized = content.replace("{{COMPANY}}", lead.company or "[Company]")
        personalized = personalized.replace("{{INDUSTRY}}", lead.industry or "[Industry]")
        personalized = personalized.replace("{{PAIN_POINT}}", lead.pain_point or "[Pain Point]")
        
        # Replace CTA URL placeholder
        personalized = personalized.replace("{{CTA_URL}}", cta_url)
        
        return personalized
    
    def _create_fallback_email(self, subject: str, body_html: str, lead: Lead) -> str:
        """
        Create a basic fallback email if template rendering fails.
        
        Args:
            subject: Email subject
            body_html: Email body
            lead: Lead data
            
        Returns:
            Basic HTML email
        """
        fallback_html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h2>{subject}</h2>
            <div>{body_html}</div>
            <hr>
            <p style="font-size: 12px; color: #666;">
                Sent via OutreachPilot
            </p>
        </body>
        </html>
        """
        
        # Basic personalization
        fallback_html = fallback_html.replace("{{COMPANY}}", lead.company or "[Company]")
        fallback_html = fallback_html.replace("{{INDUSTRY}}", lead.industry or "[Industry]")
        fallback_html = fallback_html.replace("{{PAIN_POINT}}", lead.pain_point or "[Pain Point]")
        fallback_html = fallback_html.replace("{{CTA_URL}}", "https://example.com")
        
        return fallback_html
    
    def preview_email(
        self,
        subject: str,
        body_html: str,
        sample_lead: Optional[Lead] = None
    ) -> str:
        """
        Generate email preview with sample data.
        
        Args:
            subject: Email subject
            body_html: Email body HTML
            sample_lead: Optional lead for preview (uses sample data if None)
            
        Returns:
            Preview HTML
        """
        if not sample_lead:
            # Create sample lead data for preview
            class SampleLead:
                def __init__(self):
                    self.id = "preview-lead-id"
                    self.company = "Acme Corp"
                    self.industry = "Technology"
                    self.pain_point = "scaling customer support"
            
            sample_lead = SampleLead()
        
        # Use preview URLs instead of real tracking
        preview_cta_url = "https://example.com/preview"
        preview_unsubscribe_url = "https://example.com/unsubscribe"
        
        # Personalize content
        personalized_body = self._personalize_content(body_html, sample_lead, preview_cta_url)
        
        # Render preview (without tracking pixel)
        preview_html = self.base_template.replace("{{SUBJECT}}", subject)
        preview_html = preview_html.replace("{{BODY_HTML}}", personalized_body)
        preview_html = preview_html.replace("{{UNSUBSCRIBE_URL}}", preview_unsubscribe_url)
        preview_html = preview_html.replace("{{TRACKING_PIXEL}}", "<!-- Tracking pixel would be here -->")
        
        return preview_html
    
    def extract_text_content(self, html_content: str) -> str:
        """
        Extract plain text from HTML content for text-only email clients.
        
        Args:
            html_content: HTML content
            
        Returns:
            Plain text version
        """
        try:
            # Simple HTML to text conversion
            import re
            
            # Remove HTML tags
            text = re.sub(r'<[^>]+>', '', html_content)
            
            # Clean up whitespace
            text = re.sub(r'\s+', ' ', text)
            text = text.strip()
            
            return text
            
        except Exception as e:
            logger.error(f"Failed to extract text content: {e}")
            return html_content  # Return original if extraction fails
    
    def validate_template(self, body_html: str) -> dict:
        """
        Validate email template for required elements.
        
        Args:
            body_html: HTML body content
            
        Returns:
            Validation result with warnings and errors
        """
        warnings = []
        errors = []
        
        # Check for CTA URL placeholder
        if "{{CTA_URL}}" not in body_html:
            errors.append("Missing {{CTA_URL}} placeholder for call-to-action link")
        
        # Check for personalization placeholders
        if "{{COMPANY}}" not in body_html and "{{INDUSTRY}}" not in body_html:
            warnings.append("No personalization placeholders found ({{COMPANY}}, {{INDUSTRY}}, {{PAIN_POINT}})")
        
        # Check for basic HTML structure
        if not any(tag in body_html.lower() for tag in ['<p>', '<div>', '<span>']):
            warnings.append("No block-level HTML elements found - content may not render well")
        
        # Check for links
        if '<a ' not in body_html.lower():
            warnings.append("No links found in email body")
        
        # Check length
        text_length = len(self.extract_text_content(body_html))
        if text_length < 50:
            warnings.append("Email content is very short (less than 50 characters)")
        elif text_length > 1000:
            warnings.append("Email content is very long (more than 1000 characters)")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "text_length": text_length
        }
