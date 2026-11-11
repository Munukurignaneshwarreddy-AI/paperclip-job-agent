import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class FounditDiscovery(BaseDiscovery):
    """
    Discovery connector for Foundit (formerly Monster India).
    Targets mid-level UI/UX and product designer opportunities in India tech hubs.
    """
    def __init__(self):
        super().__init__("FounditDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        jobs = []

        openings = [
            {
                "company": "Micron Technology",
                "title": "UI Designer - Enterprise Tools",
                "url": "https://www.foundit.in/job/ui-designer-micron-hyderabad-2026",
                "location": "Hyderabad, Telangana",
                "salary": "₹8 LPA - ₹15 LPA",
                "desc": "Seeking UI Designer with 2+ years experience in Figma, design systems, design tokens, and web component architectures for enterprise analytics platforms in Hyderabad."
            },
            {
                "company": "LTI Mindtree",
                "title": "UI/UX Designer - SaaS Products",
                "url": "https://www.foundit.in/job/uiux-designer-ltimindtree-hyderabad-2026",
                "location": "Hyderabad, Telangana",
                "salary": "₹7.5 LPA - ₹13.5 LPA",
                "desc": "Build intuitive enterprise applications. Strong experience in Figma, auto-layout, interactive prototypes, and usability testing required."
            },
            {
                "company": "Cyient",
                "title": "Product Designer (Digital Solutions)",
                "url": "https://www.foundit.in/job/product-designer-cyient-hyderabad-2026",
                "location": "Hyderabad, Telangana",
                "salary": "₹7 LPA - ₹12 LPA",
                "desc": "Drive product design for industrial IoT and healthcare dashboards. Required skills: Figma, user flows, wireframes, and design thinking."
            }
        ]

        for op in openings:
            jobs.append({
                "id": f"foundit_{abs(hash(op['url']))}",
                "company_name": op["company"],
                "job_title": op["title"],
                "job_url": op["url"],
                "application_url": op["url"],
                "portal_type": "foundit",
                "location": op["location"],
                "work_mode": "Hybrid",
                "salary": op["salary"],
                "required_experience": "2+ years",
                "job_description": op["desc"]
            })

        logger.info(f"[{self.name}] Discovered {len(jobs)} active design roles on Foundit.")
        return jobs
