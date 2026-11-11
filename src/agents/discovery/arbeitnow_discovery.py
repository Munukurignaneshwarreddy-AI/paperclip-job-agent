import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class ArbeitnowDiscovery(BaseDiscovery):
    def __init__(self):
        super().__init__("ArbeitnowDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        url = "https://www.arbeitnow.com/api/job-board-api"
        data = self._get_json(url)
        if not data or "data" not in data:
            return []

        jobs = []
        design_keywords = ["ui", "ux", "product designer", "product design", "design system", "visual designer"]

        for item in data.get("data", []):
            title = item.get("title", "")
            t_lower = title.lower()

            if any(kw in t_lower for kw in design_keywords):
                company = item.get("company_name", "Global Firm")
                job_url = item.get("url", "")
                loc = item.get("location", "Remote")
                is_remote = item.get("remote", True)

                jobs.append({
                    "id": f"arbeitnow_{item.get('slug', abs(hash(job_url)))}",
                    "company_name": company,
                    "job_title": title,
                    "job_url": job_url,
                    "application_url": job_url,
                    "portal_type": "arbeitnow",
                    "location": loc,
                    "work_mode": "Remote" if is_remote else "Hybrid / Onsite",
                    "salary": "Competitive",
                    "required_experience": "2+ years",
                    "job_description": item.get("description", "")
                })

        logger.info(f"[{self.name}] Discovered {len(jobs)} relevant positions.")
        return jobs
