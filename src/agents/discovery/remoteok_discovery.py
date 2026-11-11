import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class RemoteOKDiscovery(BaseDiscovery):
    def __init__(self):
        super().__init__("RemoteOKDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        url = "https://remoteok.com/api?tag=design"
        data = self._get_json(url)
        if not data or not isinstance(data, list):
            return []

        jobs = []
        design_keywords = ["ui", "ux", "product designer", "ui/ux", "interaction", "visual designer"]

        for item in data:
            if not isinstance(item, dict) or "position" not in item:
                continue

            title = item.get("position", "")
            t_lower = title.lower()

            if any(kw in t_lower for kw in design_keywords):
                company = item.get("company", "Tech Company")
                job_url = item.get("url") or f"https://remoteok.com/l/{item.get('id')}"
                location = item.get("location") or "Remote Worldwide"

                jobs.append({
                    "id": f"rok_{item.get('id')}",
                    "company_name": company,
                    "job_title": title,
                    "job_url": job_url,
                    "application_url": item.get("apply_url") or job_url,
                    "portal_type": "remoteok",
                    "location": location,
                    "work_mode": "Remote",
                    "salary": item.get("salary") or "Competitive",
                    "required_experience": "2+ years",
                    "job_description": item.get("description", "")
                })

        logger.info(f"[{self.name}] Discovered {len(jobs)} relevant remote UI/UX positions.")
        return jobs
