#!/usr/bin/env python3
"""
Sample CSV generator for OutreachPilot leads.

This script generates a CSV file with sample B2B leads using Faker.
"""

import csv
import random
from pathlib import Path
from faker import Faker

# Initialize Faker
fake = Faker()

# Define realistic B2B data
INDUSTRIES = [
    "Technology", "Healthcare", "Finance", "Manufacturing", "Retail",
    "Education", "Real Estate", "Marketing", "Consulting", "Legal",
    "Construction", "Transportation", "Energy", "Media", "Hospitality",
    "Insurance", "Telecommunications", "Automotive", "Aerospace", "Biotechnology"
]

COMPANY_SIZES = [
    (1, 10), (11, 50), (51, 200), (201, 1000), (1001, 5000), (5001, 10000)
]

PAIN_POINTS = [
    "scaling customer support",
    "improving lead generation",
    "reducing operational costs",
    "enhancing team productivity",
    "streamlining workflows",
    "increasing sales conversion",
    "managing remote teams",
    "improving data security",
    "automating manual processes",
    "enhancing customer experience",
    "reducing time to market",
    "improving inventory management",
    "optimizing supply chain",
    "increasing brand awareness",
    "improving employee retention",
    "reducing technical debt",
    "enhancing data analytics",
    "improving compliance",
    "scaling infrastructure",
    "reducing customer churn"
]

JOB_TITLES = [
    "CEO", "CTO", "CMO", "VP of Sales", "VP of Marketing", "Head of Growth",
    "Director of Operations", "Sales Manager", "Marketing Manager", "Product Manager",
    "Business Development Manager", "Customer Success Manager", "Head of HR",
    "Finance Director", "IT Director", "Operations Manager", "Strategy Director",
    "Head of Engineering", "Chief Revenue Officer", "General Manager"
]


def generate_company_name():
    """Generate a realistic company name."""
    company_types = [
        lambda: f"{fake.company().replace(',', '').replace('Inc', '').replace('LLC', '').replace('Ltd', '').strip()}",
        lambda: f"{fake.last_name()} {random.choice(['Technologies', 'Solutions', 'Systems', 'Consulting', 'Group'])}",
        lambda: f"{random.choice(['Digital', 'Smart', 'Global', 'Advanced', 'Premier'])} {fake.word().title()} {random.choice(['Corp', 'Inc', 'LLC'])}",
        lambda: f"{fake.word().title()}{random.choice(['Tech', 'Soft', 'Labs', 'Works', 'Pro'])}"
    ]
    return random.choice(company_types)()


def generate_business_email(first_name, last_name, company):
    """Generate a realistic business email."""
    domain_name = company.lower().replace(' ', '').replace(',', '').replace('.', '')
    domain_name = ''.join(c for c in domain_name if c.isalnum())[:15]
    
    email_formats = [
        f"{first_name.lower()}.{last_name.lower()}@{domain_name}.com",
        f"{first_name.lower()}{last_name.lower()}@{domain_name}.com",
        f"{first_name[0].lower()}{last_name.lower()}@{domain_name}.com",
        f"{first_name.lower()}@{domain_name}.com",
        f"{first_name.lower()}.{last_name.lower()}@{domain_name}.io",
        f"{first_name.lower()}@{domain_name}.co"
    ]
    
    return random.choice(email_formats)


def generate_lead():
    """Generate a single lead record."""
    first_name = fake.first_name()
    last_name = fake.last_name()
    company = generate_company_name()
    industry = random.choice(INDUSTRIES)
    company_size_range = random.choice(COMPANY_SIZES)
    company_size = random.randint(company_size_range[0], company_size_range[1])
    pain_point = random.choice(PAIN_POINTS)
    
    email = generate_business_email(first_name, last_name, company)
    
    return {
        "email": email,
        "company": company,
        "industry": industry,
        "company_size": company_size,
        "pain_point": pain_point
    }


def generate_csv(num_leads=100, output_file="sample/leads_100.csv"):
    """
    Generate CSV file with sample leads.
    
    Args:
        num_leads: Number of leads to generate
        output_file: Output file path
    """
    # Ensure output directory exists
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Generate leads
    leads = []
    emails_used = set()
    
    while len(leads) < num_leads:
        lead = generate_lead()
        
        # Ensure unique emails
        if lead["email"] not in emails_used:
            emails_used.add(lead["email"])
            leads.append(lead)
    
    # Write to CSV
    fieldnames = ["email", "company", "industry", "company_size", "pain_point"]
    
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(leads)
    
    print(f"✅ Generated {num_leads} sample leads in {output_file}")
    print(f"📊 Industries: {len(set(lead['industry'] for lead in leads))}")
    print(f"📈 Company sizes: {min(lead['company_size'] for lead in leads)} - {max(lead['company_size'] for lead in leads)}")
    
    return output_path


def generate_multiple_samples():
    """Generate multiple sample files for testing."""
    samples = [
        (25, "sample/leads_25.csv"),
        (100, "sample/leads_100.csv"),
        (200, "sample/leads_200.csv")
    ]
    
    for num_leads, filename in samples:
        generate_csv(num_leads, filename)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate sample CSV leads for OutreachPilot")
    parser.add_argument("--count", "-c", type=int, default=100, help="Number of leads to generate")
    parser.add_argument("--output", "-o", default="sample/leads_100.csv", help="Output CSV file")
    parser.add_argument("--multiple", "-m", action="store_true", help="Generate multiple sample files")
    
    args = parser.parse_args()
    
    if args.multiple:
        generate_multiple_samples()
    else:
        generate_csv(args.count, args.output)
