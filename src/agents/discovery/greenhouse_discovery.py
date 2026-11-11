import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

# 30+ Top Global & Indian Tech, FinTech, SaaS, and Design Leaders on Greenhouse
EXTENDED_GREENHOUSE_COMPANIES = [
    # Design & AI Tech
    "figma", "canva", "miro", "datadog", "reddit", "vercel", "gitlab", "linear",
    "notion", "webflow", "airtable", "grammarly", "zapier",
    # FinTech & Payments (Gnaneshwar's Core Domain)
    "stripe", "coinbase", "brex", "ramp", "affirm", "chime", "plaid", "robinhood",
    "razorpay", "gusto", "monzo", "revolut", "klarna",
    # Enterprise SaaS & Platforms
    "dropbox", "instacart", "hubspot", "elastic", "mongodb", "twilio"
]

class GreenhouseDiscovery(BaseDiscovery):
    def __init__(self, companies: List[str] = None):
        super().__init__("GreenhouseDiscovery")
        self.companies = companies or EXTENDED_GREENHOUSE_COMPANIES

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        jobs = []
        design_keywords = [
            "ui", "ux", "ui/ux", "product designer", "product design",
            "interaction designer", "visual designer", "design system", "design systems"
        ]

        for company in self.companies:
            url = f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs?content=true"
            data = self._get_json(url)
            if not data or "jobs" not in data:
                continue

            for item in data.get("jobs", []):
                title = item.get("title", "")
                t_lower = title.lower()

                if any(kw in t_lower for kw in design_keywords):
                    location = item.get("location", {}).get("name", "Remote")
                    job_url = item.get("absolute_url")
                    job_id = f"gh_{company}_{item.get('id')}"

                    jobs.append({
                        "id": job_id,
                        "company_name": company.capitalize(),
                        "job_title": title,
                        "job_url": job_url,
                        "application_url": job_url,
                        "portal_type": "greenhouse",
                        "location": location,
                        "work_mode": "Remote" if "remote" in location.lower() else "Hybrid / Onsite",
                        "salary": "Competitive",
                        "required_experience": "2+ years",
                        "job_description": item.get("content", "")
                    })

        logger.info(f"[{self.name}] Discovered {len(jobs)} relevant UI/UX positions across {len(self.companies)} companies.")
        return jobs
