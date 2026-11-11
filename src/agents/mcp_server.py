#!/usr/bin/env python3
import os
import sys
import json
import logging
from typing import Dict, Any, List

# Ensure paperclip-job-agent is in path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.database.storage import JobStorage
from src.agents.matching.weighted_scorer import WeightedScorer
from src.agents.discovery.discovery_manager import DiscoveryManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [MCP-TOOL] [%(levelname)s] %(message)s")
logger = logging.getLogger("mcp_server")

class GnaneshwarJobTools:
    def __init__(self):
        self.storage = JobStorage()
        self.scorer = WeightedScorer()
        self.discovery = DiscoveryManager(storage=self.storage, scorer=self.scorer)

    def discover_jobs(self) -> Dict[str, Any]:
        """Trigger live discovery across all configured ATS platforms and feeds."""
        return self.discovery.run_discovery_pipeline()

    def get_stats(self) -> Dict[str, Any]:
        """Return counts of total discovered, excellent matches, awaiting approval, and applied."""
        return self.storage.get_stats()

    def get_top_matches(self, min_score: int = 70, limit: int = 20) -> List[Dict[str, Any]]:
        """Return prioritized list of jobs with score >= min_score."""
        return self.storage.get_jobs(min_score=min_score, limit=limit)

    def get_awaiting_approval(self) -> List[Dict[str, Any]]:
        """Return all applications that have drafts prepared and require candidate sign-off."""
        return self.storage.get_jobs(status="Awaiting Approval")

    def approve_and_submit(self, job_id: str, candidate_confirmed: bool = False) -> Dict[str, Any]:
        """
        Enforces Mandatory Approval Gate:
        Will ONLY submit if candidate_confirmed is True.
        """
        if not candidate_confirmed:
            return {
                "success": False,
                "status": "APPROVAL_REQUIRED",
                "message": "Security Guardrail: Final submission requires explicit candidate approval."
            }

        job = self.storage.get_job_by_id(job_id)
        if not job:
            return {"success": False, "status": "NOT_FOUND", "message": f"Job {job_id} not found."}

        # Update status to Applied in database
        self.storage.update_job_status(job_id, "Applied", notes="Submitted with candidate confirmation.")
        return {
            "success": True,
            "status": "Applied",
            "message": f"Application for '{job['job_title']}' at '{job['company_name']}' marked as Applied."
        }

    def reject_application(self, job_id: str, reason: str = "Candidate rejected") -> Dict[str, Any]:
        """Mark job application as Rejected / Dismissed."""
        self.storage.update_job_status(job_id, "Rejected", notes=reason)
        return {"success": True, "status": "Rejected", "message": f"Job {job_id} rejected."}

def main():
    tools = GnaneshwarJobTools()

    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        if cmd == "stats":
            print(json.dumps(tools.get_stats(), indent=2))
        elif cmd == "discover":
            res = tools.discover_jobs()
            print(json.dumps({"new_indexed": res["new_indexed"], "stats": res["stats"]}, indent=2))
        elif cmd == "top_matches":
            min_score = int(sys.argv[2]) if len(sys.argv) > 2 else 70
            print(json.dumps(tools.get_top_matches(min_score=min_score), indent=2))
        elif cmd == "awaiting_approval":
            print(json.dumps(tools.get_awaiting_approval(), indent=2))
        else:
            print(f"Unknown command '{cmd}'. Available: stats, discover, top_matches, awaiting_approval")
    else:
        # Standard MCP listen loop (JSON-RPC or simple stats)
        print(json.dumps(tools.get_stats(), indent=2))

if __name__ == "__main__":
    main()
