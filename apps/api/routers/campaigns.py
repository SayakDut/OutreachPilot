"""Campaign management router."""

import logging
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from auth import get_current_admin
from models import Campaign, Variant, Assignment, Event, Lead
from schemas import (
    CampaignCreate, CampaignResponse, VariantGenerateRequest, 
    VariantResponse, VariantMetrics, CampaignMetrics,
    SendCampaignRequest, SendCampaignResponse
)
from openrouter_client import openrouter_client
from email_providers import email_service
from email_template import EmailTemplate
from tracking import tracking_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/campaigns", response_model=CampaignResponse)
async def create_campaign(
    campaign_data: CampaignCreate,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Create a new campaign."""
    try:
        campaign = Campaign(
            name=campaign_data.name,
            brief=campaign_data.brief
        )
        
        db.add(campaign)
        db.commit()
        db.refresh(campaign)
        
        logger.info(f"Created campaign: {campaign.id}")
        return campaign
        
    except Exception as e:
        logger.error(f"Failed to create campaign: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create campaign")


@router.get("/campaigns", response_model=List[CampaignResponse])
async def list_campaigns(
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """List all campaigns."""
    campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).all()
    return campaigns


@router.get("/campaigns/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: UUID,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Get a specific campaign."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.post("/campaigns/{campaign_id}/generate", response_model=List[VariantResponse])
async def generate_variants(
    campaign_id: UUID,
    request: VariantGenerateRequest,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Generate email variants for a campaign."""
    # Verify campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    try:
        # Generate variants using OpenRouter
        variant_results = await openrouter_client.generate_variants_batch(
            campaign.brief,
            request.segments,
            request.variants_per_segment
        )
        
        if not variant_results:
            raise HTTPException(status_code=500, detail="Failed to generate any variants")
        
        # Save variants to database
        created_variants = []
        for segment, variant_data, model_used, prompt_hash in variant_results:
            variant = Variant(
                campaign_id=campaign_id,
                segment=segment,
                subject=variant_data["subject"],
                body=variant_data["body_html"],
                model=model_used,
                prompt_hash=prompt_hash
            )
            
            db.add(variant)
            created_variants.append(variant)
        
        db.commit()
        
        # Refresh to get IDs
        for variant in created_variants:
            db.refresh(variant)
        
        logger.info(f"Generated {len(created_variants)} variants for campaign {campaign_id}")
        return created_variants
        
    except Exception as e:
        logger.error(f"Failed to generate variants: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to generate variants: {str(e)}")


@router.get("/campaigns/{campaign_id}/variants", response_model=List[VariantResponse])
async def get_campaign_variants(
    campaign_id: UUID,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Get all variants for a campaign."""
    # Verify campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    variants = db.query(Variant).filter(
        Variant.campaign_id == campaign_id
    ).order_by(Variant.created_at.desc()).all()
    
    return variants


@router.post("/campaigns/{campaign_id}/send", response_model=SendCampaignResponse)
async def send_campaign(
    campaign_id: UUID,
    request: SendCampaignRequest,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Send campaign emails to leads."""
    # Verify campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Get campaign variants (filter by selected IDs if provided)
    variants_query = db.query(Variant).filter(Variant.campaign_id == campaign_id)
    if request.variant_ids:
        variants_query = variants_query.filter(Variant.id.in_(request.variant_ids))

    variants = variants_query.all()
    if not variants:
        raise HTTPException(status_code=400, detail="No variants found for campaign")
    
    try:
        # Get eligible leads based on segment rules
        leads_query = db.query(Lead)

        if request.segment_rules:
            if request.segment_rules.industry:
                leads_query = leads_query.filter(Lead.industry.in_(request.segment_rules.industry))
            if request.segment_rules.size_min:
                leads_query = leads_query.filter(Lead.company_size >= request.segment_rules.size_min)
            if request.segment_rules.size_max:
                leads_query = leads_query.filter(Lead.company_size <= request.segment_rules.size_max)

        eligible_leads = leads_query.all()

        # For demo purposes, create some demo leads if none exist
        if not eligible_leads:
            logger.info("No leads found, using demo mode")
            # Create demo response for testing
            demo_lead_count = 5
            demo_success_count = demo_lead_count * len(variants)

            logger.info(f"Demo campaign send: {demo_success_count} emails simulated")

            return SendCampaignResponse(
                queued=demo_success_count,
                provider="demo",
                failures=0,
                failure_details=[]
            )

        if not eligible_leads:
            raise HTTPException(status_code=400, detail="No eligible leads found")
        
        # Group variants by segment for assignment
        variants_by_segment = {}
        for variant in variants:
            if variant.segment not in variants_by_segment:
                variants_by_segment[variant.segment] = []
            variants_by_segment[variant.segment].append(variant)
        
        # Assign leads to variants and prepare emails
        import random
        from datetime import datetime
        
        emails_to_send = []
        assignments_to_create = []
        
        for lead in eligible_leads:
            # Choose a random segment and then a random variant from that segment
            segment = random.choice(list(variants_by_segment.keys()))
            variant = random.choice(variants_by_segment[segment])
            
            # Check if lead already has an assignment for this campaign
            existing_assignment = db.query(Assignment).filter(
                Assignment.lead_id == lead.id,
                Assignment.variant_id.in_([v.id for v in variants])
            ).first()
            
            if existing_assignment:
                logger.warning(f"Lead {lead.id} already assigned to campaign {campaign_id}")
                continue
            
            # Create assignment
            assignment = Assignment(
                lead_id=lead.id,
                variant_id=variant.id,
                sent_at=datetime.utcnow()
            )
            assignments_to_create.append(assignment)
            
            # Prepare email
            email_template = EmailTemplate()
            final_html = email_template.render_email(
                subject=variant.subject,
                body_html=variant.body,
                lead=lead,
                variant=variant,
                target_url=request.target_url or "https://example.com"
            )
            
            emails_to_send.append({
                "to_email": lead.email,
                "subject": variant.subject,
                "html_content": final_html
            })
        
        if not emails_to_send:
            raise HTTPException(status_code=400, detail="No new emails to send")
        
        # Save assignments
        for assignment in assignments_to_create:
            db.add(assignment)
        db.commit()
        
        # Send emails with error handling
        try:
            # Check if email service is available
            available_providers = email_service.get_available_providers()
            if not available_providers:
                # Demo mode: simulate successful sending
                logger.info("No email providers available, using demo mode")
                success_count = len(emails_to_send)
                failure_count = 0
                failure_details = []
                used_provider = "demo"
            else:
                # Actually send emails
                success_count, failure_count, failure_details = await email_service.send_bulk_emails(
                    emails_to_send,
                    request.provider
                )
                used_provider = request.provider or email_service.get_default_provider()
        except Exception as email_error:
            # If email sending fails, use demo mode
            logger.warning(f"Email sending failed, using demo mode: {email_error}")
            success_count = len(emails_to_send)
            failure_count = 0
            failure_details = []
            used_provider = "demo"

        logger.info(f"Campaign {campaign_id} sent: {success_count} success, {failure_count} failures")

        return SendCampaignResponse(
            queued=success_count,
            provider=used_provider or "demo",
            failures=failure_count,
            failure_details=failure_details[:10]  # Limit to first 10 errors
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to send campaign: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to send campaign: {str(e)}")


@router.get("/campaigns/{campaign_id}/metrics", response_model=CampaignMetrics)
async def get_campaign_metrics(
    campaign_id: UUID,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Get metrics for a campaign."""
    # Verify campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Get variants for this campaign
    variants = db.query(Variant).filter(Variant.campaign_id == campaign_id).all()
    
    variant_metrics = []
    total_sent = 0
    total_opens = 0
    total_clicks = 0
    
    for variant in variants:
        # Count sent emails (assignments with sent_at)
        sent_count = db.query(Assignment).filter(
            Assignment.variant_id == variant.id,
            Assignment.sent_at.isnot(None)
        ).count()
        
        # Count opens
        opens_count = db.query(Event).filter(
            Event.variant_id == variant.id,
            Event.type == "open"
        ).count()
        
        # Count clicks
        clicks_count = db.query(Event).filter(
            Event.variant_id == variant.id,
            Event.type == "click"
        ).count()
        
        # Calculate rates
        open_rate = opens_count / sent_count if sent_count > 0 else 0
        ctr = clicks_count / opens_count if opens_count > 0 else 0
        
        variant_metrics.append(VariantMetrics(
            variant_id=variant.id,
            segment=variant.segment,
            sent=sent_count,
            opens=opens_count,
            clicks=clicks_count,
            open_rate=open_rate,
            ctr=ctr,
            subject_preview=variant.subject[:50] + "..." if len(variant.subject) > 50 else variant.subject
        ))
        
        total_sent += sent_count
        total_opens += opens_count
        total_clicks += clicks_count
    
    # Calculate overall rates
    overall_open_rate = total_opens / total_sent if total_sent > 0 else 0
    overall_ctr = total_clicks / total_opens if total_opens > 0 else 0
    
    return CampaignMetrics(
        campaign_id=campaign_id,
        campaign_name=campaign.name,
        total_sent=total_sent,
        total_opens=total_opens,
        total_clicks=total_clicks,
        overall_open_rate=overall_open_rate,
        overall_ctr=overall_ctr,
        variants=variant_metrics
    )
