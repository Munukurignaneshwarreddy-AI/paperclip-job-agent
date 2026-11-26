#!/usr/bin/env python3
"""
Candidate Onboarding & Reset Script
Configures the Paperclip Autonomous Job Agent for a new candidate on any machine.
"""

import os
import sys
import shutil
import json
import sqlite3
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")
DRAFTS_DIR = os.path.join(DATA_DIR, "drafts")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
SCREENSHOTS_DIR = os.path.join(REPORTS_DIR, "screenshots")

def prompt_default(prompt_text, default_val=""):
    suffix = f" [{default_val}]: " if default_val else ": "
    val = input(prompt_text + suffix).strip()
    return val if val else default_val

def onboard_new_candidate():
    print("=" * 70)
    print("🚀 ONBOARDING NEW CANDIDATE FOR AUTONOMOUS JOB AGENT")
    print("=" * 70)
    print("This wizard will configure the agent for a new user and reset tracking.\n")

    # 1. Personal Information
    full_name = prompt_default("Candidate Full Name", "Jane Doe")
    first_name = full_name.split()[0] if full_name else "Jane"
    last_name = full_name.split()[-1] if len(full_name.split()) > 1 else ""

    email = prompt_default("Candidate Email", "jane.doe@example.com")
    phone = prompt_default("Phone Number (with country code)", "+91 9876543210")
    city = prompt_default("Current City", "Hyderabad")
    state = prompt_default("State", "Telangana")
    country = prompt_default("Country", "India")

    # 2. Online Presence
    linkedin = prompt_default("LinkedIn Profile URL", "https://linkedin.com/in/janedoe")
    portfolio = prompt_default("Portfolio / GitHub URL", linkedin)

    # 3. Job & Experience Preferences
    roles_str = prompt_default("Target Roles (comma-separated)", "UI/UX Designer, Product Designer")
    target_roles = [r.strip() for r in roles_str.split(",") if r.strip()]

    exp_years = float(prompt_default("Total Years of Experience", "2.0"))
    current_company = prompt_default("Current Employer (will be strictly blacklisted)", "")
    
    current_ctc = prompt_default("Current CTC (e.g. 6.0 LPA or 80,000 USD)", "6.0")
    expected_ctc = prompt_default("Expected CTC (e.g. 8.5 LPA or 100,000 USD)", "8.5")
    notice_period = prompt_default("Notice Period (e.g. 15 days, 30 days, Immediate)", "15 days")

    # 4. Resume PDF
    print("\n📄 Resume Upload:")
    resume_source = prompt_default("Path to Candidate Authentic Resume PDF", "")
    target_resume_path = os.path.join(DATA_DIR, "resume.pdf")

    if resume_source and os.path.exists(resume_source):
        shutil.copy2(resume_source, target_resume_path)
        print(f"✓ Copied resume to: {target_resume_path}")
    else:
        if not os.path.exists(target_resume_path):
            print("⚠️ Warning: No resume found at provided path. Please place the resume PDF at data/resume.pdf")
        else:
            print(f"✓ Using existing resume at: {target_resume_path}")

    # 5. Archive / Clean Previous Run Data
    archive_choice = prompt_default("Reset previous jobs database & application history? (yes/no)", "yes").lower()
    if archive_choice in ['y', 'yes']:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_dir = os.path.join(DATA_DIR, "archive", f"run_{timestamp}")
        os.makedirs(archive_dir, exist_ok=True)

        db_path = os.path.join(DATA_DIR, "jobs.db")
        if os.path.exists(db_path):
            shutil.move(db_path, os.path.join(archive_dir, "jobs.db"))
            print(f"✓ Archived previous jobs.db to {archive_dir}")

        # Clean drafts
        if os.path.exists(DRAFTS_DIR):
            shutil.rmtree(DRAFTS_DIR)
        os.makedirs(DRAFTS_DIR, exist_ok=True)
        print("✓ Reset data/drafts/ for fresh outreach pitches.")

        # Clean screenshots
        if os.path.exists(SCREENSHOTS_DIR):
            for f in os.listdir(SCREENSHOTS_DIR):
                if f.endswith(('.png', '.jpg')):
                    try:
                        os.remove(os.path.join(SCREENSHOTS_DIR, f))
                    except Exception:
                        pass
        print("✓ Reset screenshot directory.")

    # 6. Update data/profile.json
    profile_path = os.path.join(DATA_DIR, "profile.json")
    profile = {}
    if os.path.exists(profile_path):
        try:
            with open(profile_path, "r") as f:
                profile = json.load(f)
        except Exception:
            profile = {}

    profile["personal_details"] = {
        "full_legal_name": full_name,
        "display_name": full_name,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "phone": phone,
        "city": city,
        "state": state,
        "country": country,
        "citizenship": "Indian" if country.lower() == "india" else country,
        "gender": profile.get("personal_details", {}).get("gender", "Prefer not to disclose"),
        "languages": ["English"]
    }

    profile["online_presence"] = {
        "linkedin": linkedin,
        "portfolio": portfolio,
        "github": portfolio if "github" in portfolio else None
    }

    profile["work_authorization"] = {
        "authorized_in_india": True if country.lower() == "india" else False,
        "notice_period_text": notice_period,
        "earliest_joining": f"Within {notice_period}"
    }

    profile["resume_settings"] = {
        "lock_original_resume": True,
        "original_resume_path": "data/resume.pdf",
        "rule": "Only apply with candidate authentic resume. Do not fabricate or rewrite resume."
    }

    if current_company:
        profile["current_employment"] = {
            "company": current_company,
            "title": target_roles[0] if target_roles else "Specialist"
        }

    with open(profile_path, "w") as f:
        json.dump(profile, f, indent=2)
    print("✓ Updated data/profile.json")

    # 7. Update data/job_preferences.json
    pref_path = os.path.join(DATA_DIR, "job_preferences.json")
    prefs = {}
    if os.path.exists(pref_path):
        try:
            with open(pref_path, "r") as f:
                prefs = json.load(f)
        except Exception:
            prefs = {}

    prefs["target_roles"] = target_roles
    prefs["experience_level"] = {
        "min_years": max(0.0, exp_years - 1.0),
        "max_years": exp_years + 3.0,
        "candidate_years": exp_years
    }
    prefs["locations"] = {
        "preferred_city": city,
        "country": country,
        "relocation_allowed": True,
        "remote_allowed": True,
        "hybrid_allowed": True
    }
    try:
        cur_num = float(re.sub(r'[^0-9.]', '', str(current_ctc)))
    except Exception:
        cur_num = 6.0
    try:
        exp_num = float(re.sub(r'[^0-9.]', '', str(expected_ctc)))
    except Exception:
        exp_num = 8.5

    prefs["salary"] = {
        "current_lpa": cur_num,
        "expected_lpa": exp_num,
        "currency": "INR" if country.lower() == "india" else "USD"
    }

    blacklist_companies = []
    if current_company:
        blacklist_companies.append(current_company.upper())
    prefs["blacklist"] = {
        "companies": blacklist_companies,
        "titles": ["Director", "VP", "Vice President", "Intern", "Staff", "Principal"]
    }

    with open(pref_path, "w") as f:
        json.dump(prefs, f, indent=2)
    print("✓ Updated data/job_preferences.json")

    print("\n" + "=" * 70)
    print("🎉 ONBOARDING COMPLETE!")
    print(f"Candidate: {full_name} ({email} | {phone})")
    print(f"Target Roles: {', '.join(target_roles)} | Location: {city}")
    print(f"Blacklist: {current_company if current_company else 'None'}")
    print("=" * 70)
    print("\nNext Steps on this Laptop:")
    print("1. In Antigravity, ask: 'Discover jobs matching my profile across all portals'")
    print("2. Ask: 'Apply to top matched jobs in real-time'")
    print("3. Check and approve recruiter drafts in data/drafts/")
    print("=" * 70)

if __name__ == "__main__":
    onboard_new_candidate()
