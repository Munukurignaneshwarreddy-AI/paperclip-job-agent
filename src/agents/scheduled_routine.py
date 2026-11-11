#!/usr/bin/env python3
"""
Autonomous Daily Morning Routine for Gnaneshwar AI
Runs at 8:00 AM daily (or on demand):
1. Discovers fresh jobs across all 10 portals.
2. Identifies top-matching roles (Score >= 75%).
3. Automatically tailors resumes & cover letters.
4. Prepares application drafts in Playwright.
5. Queues them in the Approval Center for 1-click candidate sign-off.
"""

import os
import sys
import logging
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.database.storage import JobStorage
from src.agents.matching.weighted_scorer import WeightedScorer
from src.agents.discovery.discovery_manager import DiscoveryManager
from src.automation.automation_service import AutomationService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [MORNING-ROUTINE] [%(levelname)s] %(message)s"
)
logger = logging.getLogger("scheduled_routine")

def run_morning_automation(auto_draft_top_n: int = 5):
    logger.info("==================================================================")
    logger.info(f"🌅 STARTING DAILY MORNING JOB HUNT ROUTINE: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    logger.info("Candidate: M. Gnaneshwar Reddy (UI/UX Designer, Hyderabad / Remote)")
    logger.info("==================================================================")

    storage = JobStorage()
    scorer = WeightedScorer()
    discovery_mgr = DiscoveryManager(storage=storage, scorer=scorer)
    automation_svc = AutomationService(headless=True)

    # Step 1: Run Multi-Portal Discovery
    logger.info("Step 1: Scanning 10 job portals for UI/UX & Product Design opportunities...")
    disc_res = discovery_mgr.run_discovery_pipeline()
    logger.info(f"Discovery complete. Newly indexed: {disc_res['new_indexed']}, Refreshed: {disc_res['refreshed']}")

    # Step 2: Query top matches that don't have drafts prepared yet
    top_jobs = storage.get_jobs(status="Discovered", min_score=75, limit=auto_draft_top_n)
    if not top_jobs:
        # Check 'Under Review' status
        top_jobs = storage.get_jobs(status="Under Review", min_score=75, limit=auto_draft_top_n)

    logger.info(f"Step 2: Found {len(top_jobs)} high-match roles (Score >= 75%) ready for autonomous drafting.")

    # Step 3: Autonomously prepare drafts for top matches
    prepared_count = 0
    for j in top_jobs:
        logger.info(f"   Drafting application: [{j['match_score']}%] {j['job_title']} @ {j['company_name']}")
        try:
            res = automation_svc.prepare_application_draft(j["id"])
            if res.get("success"):
                prepared_count += 1
        except Exception as e:
            logger.warning(f"Drafting encountered note for {j['id']}: {e}")

    automation_svc.close()

    # Step 4: Summary stats
    stats = storage.get_stats()
    logger.info("==================================================================")
    logger.info(f"🎉 MORNING ROUTINE FINISHED SUCCESSFULLY:")
    logger.info(f"   • Total Opportunities: {stats['total_discovered']}")
    logger.info(f"   • High-Match Roles:    {stats['good_matches'] + stats['excellent_matches']}")
    logger.info(f"   • Drafts Ready for Sign-Off: {stats['awaiting_approval']} (New today: {prepared_count})")
    logger.info(f"   • Dashboard: http://localhost:8000 (Open to review & approve)")
    logger.info("==================================================================")

if __name__ == "__main__":
    run_morning_automation()
