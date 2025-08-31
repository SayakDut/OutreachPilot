"""Pydantic schemas for API request/response models."""

from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


# Base schemas
class BaseResponse(BaseModel):
    """Base response model."""
    success: bool = True
    message: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response model."""
    code: int
    message: str
    details: Optional[Dict[str, Any]] = None


# Campaign schemas
class CampaignCreate(BaseModel):
    """Schema for creating a campaign."""
    name: str = Field(..., min_length=1, max_length=255)
    brief: str = Field(..., min_length=1)


class CampaignResponse(BaseModel):
    """Schema for campaign response."""
    id: UUID
    name: str
    brief: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Lead schemas
class LeadCreate(BaseModel):
    """Schema for creating a lead."""
    email: EmailStr
    company: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[int] = Field(None, ge=1)
    pain_point: Optional[str] = None


class LeadResponse(BaseModel):
    """Schema for lead response."""
    id: UUID
    email: str
    company: Optional[str]
    industry: Optional[str]
    company_size: Optional[int]
    pain_point: Optional[str]
    
    class Config:
        from_attributes = True


class LeadUploadResponse(BaseModel):
    """Schema for lead upload response."""
    inserted: int
    skipped: int
    errors: List[str] = []


# Variant schemas
class VariantGenerateRequest(BaseModel):
    """Schema for generating variants."""
    segments: List[str] = Field(..., min_items=1)
    variants_per_segment: int = Field(default=2, ge=1, le=5)


class VariantResponse(BaseModel):
    """Schema for variant response."""
    id: UUID
    campaign_id: UUID
    segment: str
    subject: str
    body: str
    model: str
    prompt_hash: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Email sending schemas
class SegmentRules(BaseModel):
    """Schema for segment filtering rules."""
    industry: Optional[List[str]] = None
    size_min: Optional[int] = Field(None, ge=1)
    size_max: Optional[int] = Field(None, ge=1)


class SendCampaignRequest(BaseModel):
    """Schema for sending campaign."""
    provider: Optional[str] = Field(None, pattern="^(resend|sendgrid)$")
    segment_rules: Optional[SegmentRules] = None
    target_url: Optional[str] = Field(None, pattern="^https?://")
    variant_ids: Optional[List[UUID]] = Field(None, description="Specific variant IDs to send")


class SendCampaignResponse(BaseModel):
    """Schema for send campaign response."""
    queued: int
    provider: str
    failures: int = 0
    failure_details: List[str] = []


# Metrics schemas
class VariantMetrics(BaseModel):
    """Schema for variant metrics."""
    variant_id: UUID
    segment: str
    sent: int
    opens: int
    clicks: int
    open_rate: float = Field(..., ge=0, le=1)
    ctr: float = Field(..., ge=0, le=1)  # Click-through rate
    subject_preview: str


class CampaignMetrics(BaseModel):
    """Schema for campaign metrics."""
    campaign_id: UUID
    campaign_name: str
    total_sent: int
    total_opens: int
    total_clicks: int
    overall_open_rate: float
    overall_ctr: float
    variants: List[VariantMetrics]


# Event schemas
class EventCreate(BaseModel):
    """Schema for creating an event."""
    lead_id: UUID
    variant_id: UUID
    type: str = Field(..., pattern="^(open|click)$")
    extra: Optional[Dict[str, Any]] = None


class EventResponse(BaseModel):
    """Schema for event response."""
    id: UUID
    lead_id: UUID
    variant_id: UUID
    type: str
    ts: datetime
    extra: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


# Health check schema
class HealthResponse(BaseModel):
    """Schema for health check response."""
    status: str
    service: str
    version: str
