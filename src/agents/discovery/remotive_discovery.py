import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class RemotiveDiscovery(BaseDiscovery):
    def __init__(self):
        super().__init__("RemotiveDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        url = "https://remotive.com/api/remote-jobs?category=design"
        data = self._get_json(url)
        if not data or "jobs" not in data:
            return []

        jobs = []
        design_keywords = ["ui", "ux", "ui/ux", "product designer", "product design", "interaction", "visual designer"]

        for item in data.get("jobs", []):
            title = item.get("title", "")
            t_lower = title.lower()

            if any(kw in t_lower for kw in design_keywords):
                company = item.get("company_name", "Tech Startup")
                job_url = item.get("url", "")
                candidate_loc = item.get("candidate_required_location", "Remote Worldwide")

                jobs.append({
                    "id": f"remotive_{item.get('id')}",
                    "company_name": company,
                    "job_title": title,
                    "job_url": job_url,
                    "application_url": job_url,
                    "portal_type": "remotive",
                    "location": candidate_loc or "Remote",
                    "work_mode": "Remote",
                    "salary": item.get("salary") or "Competitive",
                    "required_experience": "2+ years",
                    "job_description": item.get("description", "")
                })

        logger.info(f"[{self.name}] Discovered {len(jobs)} relevant remote UI/UX positions.")
        return jobs
