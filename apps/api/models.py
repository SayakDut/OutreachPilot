"""Database models for OutreachPilot."""

import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column, String, Text, Integer, DateTime, ForeignKey, 
    CheckConstraint, Index, JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()


class Campaign(Base):
    """Campaign model for organizing email outreach campaigns."""
    
    __tablename__ = "campaigns"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    brief = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    variants = relationship("Variant", back_populates="campaign", cascade="all, delete-orphan")


class Lead(Base):
    """Lead model for storing B2B contact information."""
    
    __tablename__ = "leads"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, nullable=False)
    company = Column(String)
    industry = Column(String)
    company_size = Column(Integer)
    pain_point = Column(String)
    
    # Relationships
    assignments = relationship("Assignment", back_populates="lead", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="lead", cascade="all, delete-orphan")


class Variant(Base):
    """Email variant model for A/B testing different email content."""
    
    __tablename__ = "variants"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    segment = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    body = Column(Text, nullable=False)  # Final HTML with placeholders
    model = Column(String, nullable=False)  # OpenRouter model used
    prompt_hash = Column(String, nullable=False)  # Hash of the prompt for deduplication
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    campaign = relationship("Campaign", back_populates="variants")
    assignments = relationship("Assignment", back_populates="variant", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="variant", cascade="all, delete-orphan")


class Assignment(Base):
    """Assignment model for tracking which leads get which variants."""
    
    __tablename__ = "assignments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("variants.id", ondelete="CASCADE"), nullable=False)
    sent_at = Column(DateTime(timezone=True))
    
    # Relationships
    lead = relationship("Lead", back_populates="assignments")
    variant = relationship("Variant", back_populates="assignments")
    
    # Constraints
    __table_args__ = (
        Index("idx_assignments_sent_at", "sent_at"),
        # Unique constraint to prevent duplicate assignments
        Index("idx_assignments_unique", "lead_id", "variant_id", unique=True),
    )


class Event(Base):
    """Event model for tracking email opens and clicks."""
    
    __tablename__ = "events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("variants.id", ondelete="CASCADE"), nullable=False)
    type = Column(String, nullable=False)
    ts = Column(DateTime(timezone=True), server_default=func.now())
    extra = Column(JSON)  # Additional event data
    
    # Relationships
    lead = relationship("Lead", back_populates="events")
    variant = relationship("Variant", back_populates="events")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("type IN ('open', 'click')", name="check_event_type"),
        Index("idx_events_variant_ts", "variant_id", "ts"),
        Index("idx_events_lead_ts", "lead_id", "ts"),
    )
