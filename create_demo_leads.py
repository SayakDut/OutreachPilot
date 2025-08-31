#!/usr/bin/env python3
"""Script to create demo leads for testing send campaign functionality."""

import requests
import json

# API configuration
API_BASE = "http://localhost:8000"
ADMIN_PASS = "dev-admin-pass"

headers = {
    "Content-Type": "application/json",
    "x-admin-pass": ADMIN_PASS
}

# Demo leads data
demo_leads = [
    {
        "first_name": "John",
        "last_name": "Smith",
        "email": "john.smith@techcorp.com",
        "company": "TechCorp Inc",
        "title": "CEO",
        "industry": "Technology",
        "company_size": 150,
        "location": "San Francisco, CA"
    },
    {
        "first_name": "Sarah",
        "last_name": "Johnson",
        "email": "sarah.j@innovate.io",
        "company": "Innovate Solutions",
        "title": "CTO",
        "industry": "Software",
        "company_size": 75,
        "location": "Austin, TX"
    },
    {
        "first_name": "Michael",
        "last_name": "Chen",
        "email": "m.chen@dataflow.com",
        "company": "DataFlow Analytics",
        "title": "VP of Engineering",
        "industry": "Analytics",
        "company_size": 200,
        "location": "Seattle, WA"
    },
    {
        "first_name": "Emily",
        "last_name": "Rodriguez",
        "email": "emily@cloudtech.net",
        "company": "CloudTech Systems",
        "title": "Head of Product",
        "industry": "Cloud Computing",
        "company_size": 120,
        "location": "Denver, CO"
    },
    {
        "first_name": "David",
        "last_name": "Wilson",
        "email": "d.wilson@aiventures.com",
        "company": "AI Ventures",
        "title": "Founder",
        "industry": "Artificial Intelligence",
        "company_size": 50,
        "location": "Boston, MA"
    }
]

def create_leads():
    """Create demo leads via API."""
    print("Creating demo leads...")
    
    for lead_data in demo_leads:
        try:
            response = requests.post(
                f"{API_BASE}/api/leads",
                headers=headers,
                json=lead_data
            )
            
            if response.status_code == 200:
                lead = response.json()
                print(f"✅ Created lead: {lead['first_name']} {lead['last_name']} at {lead['company']}")
            else:
                print(f"❌ Failed to create lead {lead_data['first_name']} {lead_data['last_name']}: {response.text}")
                
        except Exception as e:
            print(f"❌ Error creating lead {lead_data['first_name']} {lead_data['last_name']}: {e}")

def check_existing_leads():
    """Check if leads already exist."""
    try:
        response = requests.get(f"{API_BASE}/api/leads", headers=headers)
        if response.status_code == 200:
            leads = response.json()
            print(f"Found {len(leads)} existing leads in database")
            return len(leads)
        else:
            print(f"Failed to check existing leads: {response.text}")
            return 0
    except Exception as e:
        print(f"Error checking leads: {e}")
        return 0

if __name__ == "__main__":
    print("🚀 Demo Leads Creator")
    print("=" * 50)
    
    # Check existing leads
    existing_count = check_existing_leads()
    
    if existing_count >= 5:
        print(f"✅ Already have {existing_count} leads, skipping creation")
    else:
        print(f"Creating {len(demo_leads)} demo leads...")
        create_leads()
        print("\n✅ Demo leads creation completed!")
        
    print("\n🎯 You can now test the Send Campaign functionality!")
