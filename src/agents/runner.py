#!/usr/bin/env python3
"""
Autonomous Paperclip Heartbeat Runner for Gnaneshwar AI
Can be triggered by:
- Paperclip Heartbeat Scheduler
- Cron job (e.g., 8:00 AM daily)
- Direct CLI execution
"""

import os
import sys
import logging

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.agents.mcp_server import GnaneshwarJobTools

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [GNANESHWAR-AGENT] [%(levelname)s] %(message)s"
)
logger = logging.getLogger("runner")

def run_heartbeat():
    logger.info("==================================================================")
    logger.info("🚀 STARTING AUTONOMOUS JOB APPLICATION AGENT HEARTBEAT")
    logger.info("Candidate: M. Gnaneshwar Reddy (UI/UX & AI Product Designer)")
    logger.info("Location: Hyderabad, India | Target Salary: ₹8.5 LPA")
    logger.info("Guardrail: Zero unapproved submissions (HITL approval mandatory)")
    logger.info("==================================================================")

    tools = GnaneshwarJobTools()

    # Step 1: Check pending approvals
    pending = tools.get_awaiting_approval()
    if pending:
        logger.warning(f"⚠️ {len(pending)} applications are waiting for your approval in the dashboard.")

    # Step 2: Run Job Discovery
    logger.info("Step 1: Running live discovery across Greenhouse, RemoteOK & WeWorkRemotely...")
    disc_res = tools.discover_jobs()
    logger.info(f"Discovery complete. Newly indexed: {disc_res['new_indexed']}, Refreshed: {disc_res['refreshed']}")

    # Step 3: Prioritize top matches
    top_matches = tools.get_top_matches(min_score=70, limit=5)
    logger.info(f"Step 2: Found {len(top_matches)} active roles meeting match threshold (Score >= 70):")
    for j in top_matches:
        logger.info(f"   • [{j['match_score']}/100 - {j['match_tier']}] {j['job_title']} @ {j['company_name']} ({j['location']})")

    # Step 4: Summary stats
    stats = tools.get_stats()
    logger.info("------------------------------------------------------------------")
    logger.info(f"📊 SYSTEM STATUS SUMMARY:")
    logger.info(f"   • Total Discovered:   {stats['total_discovered']}")
    logger.info(f"   • Excellent Matches:  {stats['excellent_matches']}")
    logger.info(f"   • Good Matches:       {stats['good_matches']}")
    logger.info(f"   • Awaiting Approval:  {stats['awaiting_approval']}")
    logger.info(f"   • Applied to Date:    {stats['applied']}")
    logger.info("==================================================================")

if __name__ == "__main__":
    run_heartbeat()
