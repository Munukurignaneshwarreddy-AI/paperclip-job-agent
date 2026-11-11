import os
import json
import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, Any, List

from .discovery.discovery_manager import DiscoveryManager
from .matching.weighted_scorer import WeightedScorer
from .outreach.email_drafter import EmailDrafter
from ..database.storage import JobStorage

logger = logging.getLogger(__name__)

class DailyJobHunter:
    """
    Daily First-Mover Job Hunting & Application Engine.
    Executes automated crawl across 16 portals, filters for new postings (< 24h),
    scores with 6-dimension weighted engine, generates recruiter pitches,
    and queues high-priority positions for immediate application.
    """
    def __init__(self, storage: JobStorage = None, scorer: WeightedScorer = None, drafter: EmailDrafter = None):
        self.storage = storage or JobStorage()
        self.scorer = scorer or WeightedScorer()
        self.drafter = drafter or EmailDrafter()
        self.discovery_mgr = DiscoveryManager(storage=self.storage, scorer=self.scorer)
        
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.abspath(os.path.join(base_dir, "..", ".."))
        self.reports_dir = os.path.join(self.project_root, "reports", "daily_runs")
        os.makedirs(self.reports_dir, exist_ok=True)

    def execute_daily_run(self) -> Dict[str, Any]:
        """
        Executes complete daily first-mover cycle:
        1. Run discovery across all 16 portals
        2. Identify newly posted jobs
        3. Score & filter candidates
        4. Auto-generate recruiter drafts for top matches
        5. Generate and persist daily report
        """
        run_start = datetime.utcnow()
        logger.info(f"🚀 Starting Daily First-Mover Hunt at {run_start.isoformat()}...")

        # 1. Run discovery
        discovery_results = self.discovery_mgr.run_discovery_pipeline()

        # 2. Query top matches discovered today
        conn = sqlite3.connect(self.storage.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Fetch jobs discovered in the last 24 hours with score >= 75
        cutoff = (datetime.utcnow() - timedelta(hours=24)).isoformat()
        cursor.execute("""
            SELECT * FROM jobs 
            WHERE date_discovered >= ? 
            ORDER BY match_score DESC
        """, (cutoff,))
        recent_jobs = [dict(row) for row in cursor.fetchall()]
        conn.close()

        # 3. Process top first-mover candidates
        tier1_jobs = [j for j in recent_jobs if j.get("match_score", 0) >= 85]
        tier2_jobs = [j for j in recent_jobs if 70 <= j.get("match_score", 0) < 85]

        # 4. Generate outreach email drafts for Tier 1 matches
        drafts_generated = []
        for job in tier1_jobs[:10]:
            try:
                draft_res = self.drafter.generate_drafts_for_job(job)
                drafts_generated.append({
                    "company": job.get("company_name"),
                    "title": job.get("job_title"),
                    "score": job.get("match_score"),
                    "draft_markdown": draft_res.get("saved_markdown_path")
                })
            except Exception as e:
                logger.warning(f"Error drafting for {job.get('company_name')}: {e}")

        # 5. Compile report
        run_date = datetime.utcnow().strftime("%Y-%m-%d")
        report = {
            "run_timestamp": run_start.isoformat(),
            "date": run_date,
            "portals_scanned": self.discovery_mgr.get_supported_portals_count(),
            "total_new_indexed": discovery_results.get("new_indexed", 0),
            "total_refreshed": discovery_results.get("refreshed", 0),
            "tier1_high_matches": len(tier1_jobs),
            "tier2_good_matches": len(tier2_jobs),
            "drafts_prepared": len(drafts_generated),
            "top_actionable_jobs": [
                {
                    "id": j.get("id"),
                    "company": j.get("company_name"),
                    "title": j.get("job_title"),
                    "portal": j.get("portal_type"),
                    "score": j.get("match_score"),
                    "status": j.get("status"),
                    "url": j.get("job_url")
                }
                for j in tier1_jobs[:15]
            ]
        }

        # Save JSON & Markdown reports
        json_report_path = os.path.join(self.reports_dir, f"daily_report_{run_date}.json")
        md_report_path = os.path.join(self.reports_dir, f"daily_report_{run_date}.md")

        with open(json_report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        md_content = f"""# 🎯 Gnaneshwar AI — Daily Job Hunt Report ({run_date})

**Execution Timestamp:** `{run_start.strftime("%Y-%m-%d %H:%M:%S UTC")}`  
**Portals Monitored:** {report['portals_scanned']} active job platforms  
**Total Fresh Postings Discovered:** {report['total_new_indexed']}  
**Tier 1 Applications Prepared (Score >= 85%):** {report['tier1_high_matches']}  

---

## ⚡ Top Actionable First-Mover Openings

| Company | Role | Portal | Match Score | Status |
| :--- | :--- | :--- | :---: | :--- |
"""
        for j in report["top_actionable_jobs"]:
            md_content += f"| **{j['company']}** | [{j['title']}]({j['url']}) | `{j['portal']}` | **{j['score']}%** | `{j['status']}` |\n"

        md_content += f"""
---

## 📬 Outreach Drafts Prepared: {len(drafts_generated)}
Recruiter and hiring manager pitch drafts have been compiled in `data/drafts/` for immediate review and manual dispatch.
"""
        with open(md_report_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        logger.info(f"Daily hunt complete! Saved report to {md_report_path}")
        report["markdown_report_path"] = md_report_path
        report["json_report_path"] = json_report_path
        return report
