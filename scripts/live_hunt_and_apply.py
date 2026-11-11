#!/usr/bin/env python3
"""
Live Real-Time Job Discovery and Application Submitter
Requires live internet access to transmit application to employer's ATS.
"""

import os
import sys
import json
import urllib.request
import urllib.parse
import re
import logging

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.database.storage import JobStorage
from src.agents.matching.weighted_scorer import WeightedScorer
from src.automation.live_submitter import LiveGreenhouseSubmitter

logging.basicConfig(level=logging.INFO, format="%(asctime)s [LIVE-APPLY] [%(levelname)s] %(message)s")
logger = logging.getLogger("live_apply")

def fetch_live_company_jobs(company_slug: str):
    url = f"https://boards-api.greenhouse.io/v1/boards/{company_slug}/jobs?content=true"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8")).get("jobs", [])
    except Exception as e:
        logger.warning(f"Could not reach {company_slug} live API: {e}")
    return []

def run_realtime_hunt_and_apply(target_companies=None, auto_submit: bool = False):
    companies = target_companies or ["bitgo", "canva", "miro", "stripe", "razorpay", "coinbase", "brex"]
    storage = JobStorage()
    scorer = WeightedScorer()
    resume_path = os.path.join(BASE_DIR, "data", "M_Gnaneshwar_Reddy_Resume.pdf")
    submitter = LiveGreenhouseSubmitter(resume_path=resume_path)

    profile_path = os.path.join(BASE_DIR, "data", "profile.json")
    with open(profile_path, "r", encoding="utf-8") as f:
        profile = json.load(f)

    candidate_info = {
        "first_name": profile["personal_details"]["first_name"],
        "last_name": profile["personal_details"]["last_name"],
        "email": profile["personal_details"]["email"],
        "phone": profile["personal_details"]["phone"],
        "location": f"{profile['personal_details']['city']}, {profile['personal_details']['country']}",
        "linkedin": profile["online_presence"]["linkedin"],
        "portfolio": profile["online_presence"]["portfolio"]
    }

    logger.info("==================================================================")
    logger.info("🌐 REAL-TIME LIVE JOB HUNT & APPLICATION SYSTEM")
    logger.info(f"Candidate: {profile['personal_details']['display_name']} ({candidate_info['email']})")
    logger.info(f"Resume Attached: {os.path.basename(resume_path)}")
    logger.info(f"Targeting active Greenhouse boards: {', '.join(companies)}")
    logger.info("==================================================================")

    design_keywords = ["product designer", "ui/ux", "ui designer", "ux designer", "interaction designer"]
    found_live_openings = []

    for comp in companies:
        logger.info(f"Scanning live Greenhouse board for '{comp}'...")
        jobs = fetch_live_company_jobs(comp)
        for j in jobs:
            title = j.get("title", "")
            if any(kw in title.lower() for kw in design_keywords):
                j_url = j.get("absolute_url")
                loc = j.get("location", {}).get("name", "Remote")
                found_live_openings.append({
                    "company": comp,
                    "title": title,
                    "url": j_url,
                    "id": j.get("id"),
                    "location": loc,
                    "description": j.get("content", "")
                })

    logger.info(f"\nDiscovered {len(found_live_openings)} LIVE active design openings currently open:")
    for idx, op in enumerate(found_live_openings):
        logger.info(f"[{idx + 1}] {op['title']} @ {op['company'].capitalize()} ({op['location']})")
        logger.info(f"    URL: {op['url']}")

    if not found_live_openings:
        logger.warning("No active design roles found across tested boards right now or network was blocked.")
        return

    # If auto_submit is True, submit to the top live match
    if auto_submit:
        target = found_live_openings[0]
        logger.info(f"\n🚀 SUBMITTING REAL APPLICATION TO: {target['title']} @ {target['company'].capitalize()}...")
        res = submitter.submit_application(target["url"], candidate_info)
        logger.info(f"Submission Result: {json.dumps(res, indent=2)}")
        if res.get("success"):
            logger.info("✅ SUCCESS! Application has reached the employer. Check your email for confirmation.")
        else:
            logger.warning(f"Submission status: {res.get('message')}")

if __name__ == "__main__":
    submit = "--submit" in sys.argv
    run_realtime_hunt_and_apply(auto_submit=submit)
