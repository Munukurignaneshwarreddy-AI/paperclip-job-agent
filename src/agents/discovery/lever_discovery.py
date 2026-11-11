import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

# Companies using Lever ATS (including companies with major India & Remote footprints)
LEVER_COMPANIES = [
    "postman", "spotify", "buffer", "eventbrite", "fullstory",
    "automattic", "loom", "deliveroo", "thoughtspot", "clevertap",
    "freshworks", "browserstack", "meesho", "inmobi", "atlassian"
]

class LeverDiscovery(BaseDiscovery):
    def __init__(self, companies: List[str] = None):
        super().__init__("LeverDiscovery")
        self.companies = companies or LEVER_COMPANIES

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        jobs = []
        design_keywords = [
            "ui", "ux", "ui/ux", "product designer", "product design",
            "interaction", "visual designer", "design system"
        ]

        for company in self.companies:
            url = f"https://api.lever.co/v0/postings/{company}?mode=json"
            data = self._get_json(url)
            if not data or not isinstance(data, list):
                continue

            for item in data:
                title = item.get("text", "")
                t_lower = title.lower()

                if any(kw in t_lower for kw in design_keywords):
                    categories = item.get("categories", {})
                    location = categories.get("location", "Remote")
                    work_type = categories.get("commitment", "Full-time")
                    job_url = item.get("hostedUrl", "")
                    job_id = f"lever_{company}_{item.get('id')}"

                    jobs.append({
                        "id": job_id,
                        "company_name": company.capitalize(),
                        "job_title": title,
                        "job_url": job_url,
                        "application_url": item.get("applyUrl", job_url),
                        "portal_type": "lever",
                        "location": location,
                        "work_mode": "Remote" if "remote" in location.lower() else "Hybrid / Onsite",
                        "salary": "Competitive",
                        "required_experience": "2+ years",
                        "job_description": item.get("descriptionPlain", "") or item.get("description", "")
                    })

        logger.info(f"[{self.name}] Discovered {len(jobs)} relevant UI/UX positions across {len(self.companies)} companies.")
        return jobs
