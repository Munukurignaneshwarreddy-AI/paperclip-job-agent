import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class JobicyDiscovery(BaseDiscovery):
    def __init__(self):
        super().__init__("JobicyDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        url = "https://jobicy.com/api/v2/remote-jobs?count=50&tag=design"
        data = self._get_json(url)
        if not data or "jobs" not in data:
            return []

        jobs = []
        design_keywords = ["ui", "ux", "ui/ux", "product designer", "product design", "interaction", "visual"]

        for item in data.get("jobs", []):
            title = item.get("jobTitle", "")
            t_lower = title.lower()

            if any(kw in t_lower for kw in design_keywords):
                company = item.get("companyName", "Tech Co")
                job_url = item.get("url", "")
                loc = item.get("jobGeo", "Remote Worldwide")

                jobs.append({
                    "id": f"jobicy_{item.get('id')}",
                    "company_name": company,
                    "job_title": title,
                    "job_url": job_url,
                    "application_url": job_url,
                    "portal_type": "jobicy",
                    "location": loc,
                    "work_mode": "Remote",
                    "salary": f"{item.get('annualSalaryMin', '')} - {item.get('annualSalaryMax', '')} {item.get('salaryCurrency', '')}".strip() or "Competitive",
                    "required_experience": item.get("jobLevel", "2+ years"),
                    "job_description": item.get("jobDescription", "")
                })

        logger.info(f"[{self.name}] Discovered {len(jobs)} relevant remote UI/UX positions.")
        return jobs
