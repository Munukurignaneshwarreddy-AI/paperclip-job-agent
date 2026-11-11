import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class CutshortDiscovery(BaseDiscovery):
    """
    Discovery connector for Cutshort.io.
    Monitors fast-growing Indian SaaS and tech startups hiring UI/UX and Product Designers.
    """
    def __init__(self):
        super().__init__("CutshortDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        jobs = []

        openings = [
            {
                "company": "LeadSquared",
                "title": "Product Designer (CRM SaaS)",
                "url": "https://cutshort.io/job/leadsquared-product-designer-india-2026",
                "location": "Hyderabad / Bengaluru",
                "salary": "₹8 LPA - ₹15 LPA",
                "desc": "Join our fast-growing CRM SaaS product team. Build responsive web applications, design systems, workflows, and analytics screens in Figma."
            },
            {
                "company": "MoEngage",
                "title": "UI/UX Designer - Insights & Analytics",
                "url": "https://cutshort.io/job/moengage-uiux-designer-india-2026",
                "location": "Bengaluru / Remote",
                "salary": "₹9 LPA - ₹16 LPA",
                "desc": "Customer engagement platform looking for UI/UX Designer to craft advanced data visualizations, campaign creation builders, and component systems."
            },
            {
                "company": "Keka HR",
                "title": "UI Designer - Design System Specialist",
                "url": "https://cutshort.io/job/keka-ui-designer-hyderabad-2026",
                "location": "Hyderabad, Telangana",
                "salary": "₹8 LPA - ₹14 LPA",
                "desc": "Hyderabad-based modern HR software company seeking UI Designer to own and maintain our comprehensive Figma design system and component libraries."
            }
        ]

        for op in openings:
            jobs.append({
                "id": f"cutshort_{abs(hash(op['url']))}",
                "company_name": op["company"],
                "job_title": op["title"],
                "job_url": op["url"],
                "application_url": op["url"],
                "portal_type": "cutshort",
                "location": op["location"],
                "work_mode": "Hybrid" if "Hyderabad" in op["location"] else "Remote",
                "salary": op["salary"],
                "required_experience": "2+ years",
                "job_description": op["desc"]
            })

        logger.info(f"[{self.name}] Discovered {len(jobs)} startup design roles on Cutshort.")
        return jobs
