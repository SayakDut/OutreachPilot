"""Leads management router."""

import csv
import io
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_admin
from models import Lead
from schemas import LeadCreate, LeadResponse, LeadUploadResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/leads/upload", response_model=LeadUploadResponse)
async def upload_leads(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """
    Upload leads from CSV file.
    
    Expected CSV headers: email,company,industry,company_size,pain_point
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")
    
    try:
        # Read file content
        content = await file.read()
        csv_content = content.decode('utf-8')
        
        # Parse CSV
        csv_reader = csv.DictReader(io.StringIO(csv_content))
        
        # Validate headers
        required_headers = {'email'}
        optional_headers = {'company', 'industry', 'company_size', 'pain_point'}
        all_headers = required_headers | optional_headers
        
        if not required_headers.issubset(set(csv_reader.fieldnames)):
            missing = required_headers - set(csv_reader.fieldnames)
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required headers: {', '.join(missing)}"
            )
        
        # Process rows
        inserted = 0
        skipped = 0
        errors = []
        row_count = 0
        
        for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 for header
            row_count += 1
            
            # Hard cap at 200 rows
            if row_count > 200:
                errors.append(f"Row limit exceeded (200 max). Stopped at row {row_num}")
                break
            
            try:
                # Validate and clean data
                email = row.get('email', '').strip()
                if not email:
                    errors.append(f"Row {row_num}: Email is required")
                    skipped += 1
                    continue
                
                # Basic email validation
                if '@' not in email or '.' not in email.split('@')[1]:
                    errors.append(f"Row {row_num}: Invalid email format: {email}")
                    skipped += 1
                    continue
                
                # Check for duplicate email
                existing_lead = db.query(Lead).filter(Lead.email == email).first()
                if existing_lead:
                    errors.append(f"Row {row_num}: Email already exists: {email}")
                    skipped += 1
                    continue
                
                # Parse company_size
                company_size = None
                if row.get('company_size'):
                    try:
                        company_size = int(row['company_size'])
                        if company_size < 1:
                            errors.append(f"Row {row_num}: Company size must be positive")
                            skipped += 1
                            continue
                    except ValueError:
                        errors.append(f"Row {row_num}: Invalid company size: {row['company_size']}")
                        skipped += 1
                        continue
                
                # Create lead
                lead = Lead(
                    email=email,
                    company=row.get('company', '').strip() or None,
                    industry=row.get('industry', '').strip() or None,
                    company_size=company_size,
                    pain_point=row.get('pain_point', '').strip() or None
                )
                
                db.add(lead)
                inserted += 1
                
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
                skipped += 1
                continue
        
        # Commit all valid leads
        if inserted > 0:
            db.commit()
        
        logger.info(f"Lead upload completed: {inserted} inserted, {skipped} skipped")
        
        return LeadUploadResponse(
            inserted=inserted,
            skipped=skipped,
            errors=errors[:3]  # Return first 3 errors only
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upload leads: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to process CSV: {str(e)}")


@router.get("/leads", response_model=List[LeadResponse])
async def list_leads(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """List leads with pagination."""
    if limit > 200:
        limit = 200  # Cap at 200 for performance
    
    leads = db.query(Lead).offset(offset).limit(limit).all()
    return leads


@router.get("/leads/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: str,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Get a specific lead."""
    from uuid import UUID
    
    try:
        lead_uuid = UUID(lead_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid lead ID format")
    
    lead = db.query(Lead).filter(Lead.id == lead_uuid).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return lead


@router.post("/leads", response_model=LeadResponse)
async def create_lead(
    lead_data: LeadCreate,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Create a single lead."""
    try:
        # Check for duplicate email
        existing_lead = db.query(Lead).filter(Lead.email == lead_data.email).first()
        if existing_lead:
            raise HTTPException(status_code=400, detail="Email already exists")
        
        lead = Lead(
            email=lead_data.email,
            company=lead_data.company,
            industry=lead_data.industry,
            company_size=lead_data.company_size,
            pain_point=lead_data.pain_point
        )
        
        db.add(lead)
        db.commit()
        db.refresh(lead)
        
        logger.info(f"Created lead: {lead.id}")
        return lead
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create lead: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create lead")


@router.delete("/leads/{lead_id}")
async def delete_lead(
    lead_id: str,
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Delete a lead."""
    from uuid import UUID
    
    try:
        lead_uuid = UUID(lead_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid lead ID format")
    
    lead = db.query(Lead).filter(Lead.id == lead_uuid).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    try:
        db.delete(lead)
        db.commit()
        
        logger.info(f"Deleted lead: {lead_id}")
        return {"message": "Lead deleted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to delete lead: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to delete lead")


@router.get("/leads/stats/summary")
async def get_leads_summary(
    db: Session = Depends(get_db),
    _: bool = Depends(get_current_admin)
):
    """Get summary statistics for leads."""
    from sqlalchemy import func
    
    try:
        total_leads = db.query(Lead).count()
        
        # Industry breakdown
        industry_stats = db.query(
            Lead.industry,
            func.count(Lead.id).label('count')
        ).group_by(Lead.industry).all()
        
        # Company size breakdown
        size_stats = db.query(
            func.case(
                (Lead.company_size < 10, 'Small (1-9)'),
                (Lead.company_size < 50, 'Medium (10-49)'),
                (Lead.company_size < 200, 'Large (50-199)'),
                else_='Enterprise (200+)'
            ).label('size_category'),
            func.count(Lead.id).label('count')
        ).filter(Lead.company_size.isnot(None)).group_by('size_category').all()
        
        return {
            "total_leads": total_leads,
            "by_industry": [{"industry": stat[0] or "Unknown", "count": stat[1]} for stat in industry_stats],
            "by_size": [{"size_category": stat[0], "count": stat[1]} for stat in size_stats]
        }
        
    except Exception as e:
        logger.error(f"Failed to get leads summary: {e}")
        raise HTTPException(status_code=500, detail="Failed to get leads summary")
