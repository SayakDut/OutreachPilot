"""Email tracking system for opens and clicks."""

import base64
import io
import logging
from datetime import datetime
from typing import Optional
from uuid import UUID
from PIL import Image
from fastapi import HTTPException
from sqlalchemy.orm import Session
from models import Event, Lead, Variant
from database import get_db

logger = logging.getLogger(__name__)

# 1x1 transparent PNG data
TRACKING_PIXEL_DATA = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)


class TrackingService:
    """Service for handling email tracking events."""
    
    @staticmethod
    def generate_tracking_pixel_url(lead_id: UUID, variant_id: UUID, base_url: str) -> str:
        """
        Generate tracking pixel URL for email opens.
        
        Args:
            lead_id: Lead UUID
            variant_id: Variant UUID
            base_url: Base URL for the tracking endpoint
            
        Returns:
            Complete tracking pixel URL
        """
        return f"{base_url}/track/open?lead_id={lead_id}&variant_id={variant_id}"
    
    @staticmethod
    def generate_click_tracking_url(
        lead_id: UUID, 
        variant_id: UUID, 
        target_url: str, 
        base_url: str
    ) -> str:
        """
        Generate click tracking URL that redirects to target.
        
        Args:
            lead_id: Lead UUID
            variant_id: Variant UUID
            target_url: Final destination URL
            base_url: Base URL for the tracking endpoint
            
        Returns:
            Complete click tracking URL
        """
        from urllib.parse import quote
        encoded_url = quote(target_url, safe='')
        return f"{base_url}/track/click?lead_id={lead_id}&variant_id={variant_id}&url={encoded_url}"
    
    @staticmethod
    async def log_open_event(
        lead_id: UUID, 
        variant_id: UUID, 
        db: Session,
        extra_data: Optional[dict] = None
    ) -> bool:
        """
        Log an email open event.
        
        Args:
            lead_id: Lead UUID
            variant_id: Variant UUID
            db: Database session
            extra_data: Additional event data
            
        Returns:
            True if logged successfully, False otherwise
        """
        try:
            # Verify lead and variant exist
            lead = db.query(Lead).filter(Lead.id == lead_id).first()
            variant = db.query(Variant).filter(Variant.id == variant_id).first()
            
            if not lead or not variant:
                logger.warning(f"Invalid lead_id {lead_id} or variant_id {variant_id} for open tracking")
                return False
            
            # Check if this is a duplicate open (within last 5 minutes)
            from sqlalchemy import and_, func
            recent_open = db.query(Event).filter(
                and_(
                    Event.lead_id == lead_id,
                    Event.variant_id == variant_id,
                    Event.type == "open",
                    Event.ts > func.now() - func.interval("5 minutes")
                )
            ).first()
            
            if recent_open:
                logger.debug(f"Duplicate open event ignored for lead {lead_id}")
                return True  # Don't log duplicate, but return success
            
            # Create open event
            event = Event(
                lead_id=lead_id,
                variant_id=variant_id,
                type="open",
                extra=extra_data or {}
            )
            
            db.add(event)
            db.commit()
            
            logger.info(f"Open event logged for lead {lead_id}, variant {variant_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to log open event: {e}")
            db.rollback()
            return False
    
    @staticmethod
    async def log_click_event(
        lead_id: UUID, 
        variant_id: UUID, 
        target_url: str,
        db: Session,
        extra_data: Optional[dict] = None
    ) -> bool:
        """
        Log an email click event.
        
        Args:
            lead_id: Lead UUID
            variant_id: Variant UUID
            target_url: URL that was clicked
            db: Database session
            extra_data: Additional event data
            
        Returns:
            True if logged successfully, False otherwise
        """
        try:
            # Verify lead and variant exist
            lead = db.query(Lead).filter(Lead.id == lead_id).first()
            variant = db.query(Variant).filter(Variant.id == variant_id).first()
            
            if not lead or not variant:
                logger.warning(f"Invalid lead_id {lead_id} or variant_id {variant_id} for click tracking")
                return False
            
            # Create click event with target URL in extra data
            event_extra = extra_data or {}
            event_extra["target_url"] = target_url
            
            event = Event(
                lead_id=lead_id,
                variant_id=variant_id,
                type="click",
                extra=event_extra
            )
            
            db.add(event)
            db.commit()
            
            logger.info(f"Click event logged for lead {lead_id}, variant {variant_id}, URL: {target_url}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to log click event: {e}")
            db.rollback()
            return False
    
    @staticmethod
    def get_tracking_pixel_response() -> tuple[bytes, dict]:
        """
        Get 1x1 transparent PNG response for tracking pixel.
        
        Returns:
            Tuple of (image_bytes, headers)
        """
        headers = {
            "Content-Type": "image/png",
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "Content-Length": str(len(TRACKING_PIXEL_DATA))
        }
        
        return TRACKING_PIXEL_DATA, headers
    
    @staticmethod
    def validate_tracking_params(lead_id: str, variant_id: str) -> tuple[UUID, UUID]:
        """
        Validate and convert tracking parameters.
        
        Args:
            lead_id: Lead ID string
            variant_id: Variant ID string
            
        Returns:
            Tuple of (lead_uuid, variant_uuid)
            
        Raises:
            HTTPException: If parameters are invalid
        """
        try:
            lead_uuid = UUID(lead_id)
            variant_uuid = UUID(variant_id)
            return lead_uuid, variant_uuid
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid lead_id or variant_id format"
            )
    
    @staticmethod
    def log_unsubscribe_event(
        lead_id: UUID,
        db: Session,
        extra_data: Optional[dict] = None
    ) -> bool:
        """
        Log an unsubscribe event.
        
        Args:
            lead_id: Lead UUID
            db: Database session
            extra_data: Additional event data
            
        Returns:
            True if logged successfully, False otherwise
        """
        try:
            # Verify lead exists
            lead = db.query(Lead).filter(Lead.id == lead_id).first()
            if not lead:
                logger.warning(f"Invalid lead_id {lead_id} for unsubscribe")
                return False
            
            # Create unsubscribe event (we'll use a generic variant_id or None)
            event_extra = extra_data or {}
            event_extra["action"] = "unsubscribe"
            
            # For unsubscribe, we might not have a specific variant, so we'll create
            # a special event type or use the most recent variant for this lead
            recent_assignment = db.query(
                Event.variant_id
            ).filter(
                Event.lead_id == lead_id
            ).order_by(Event.ts.desc()).first()
            
            if recent_assignment:
                variant_id = recent_assignment[0]
            else:
                # If no recent events, we'll skip logging or use a placeholder
                logger.warning(f"No recent variant found for unsubscribe event, lead {lead_id}")
                return True
            
            event = Event(
                lead_id=lead_id,
                variant_id=variant_id,
                type="click",  # We'll use click type with unsubscribe action in extra
                extra=event_extra
            )
            
            db.add(event)
            db.commit()
            
            logger.info(f"Unsubscribe event logged for lead {lead_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to log unsubscribe event: {e}")
            db.rollback()
            return False


# Global tracking service instance
tracking_service = TrackingService()
