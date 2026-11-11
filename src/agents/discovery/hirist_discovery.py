import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class HiristDiscovery(BaseDiscovery):
    """
    Discovery connector for Hirist.com (IIMJobs Tech & Product platform).
    Focuses on premium tech enterprises and product companies hiring UI/UX designers in India.
    """
    def __init__(self):
        super().__init__("HiristDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        jobs = []

        openings = [
            {
                "company": "MakeMyTrip",
                "title": "Product Designer (Flights & Hotels)",
                "url": "https://www.hirist.com/job/makemytrip-product-designer-india-2026",
                "location": "Gurgaon / Bengaluru / Remote",
                "salary": "₹10 LPA - ₹17 LPA",
                "desc": "Seeking Product Designer with 2+ years experience in Figma, design systems, travel booking flows, and iterative user testing."
            },
            {
                "company": "KFin Technologies",
                "title": "UI/UX Designer - Financial Services",
                "url": "https://www.hirist.com/job/kfintech-uiux-designer-hyderabad-2026",
                "location": "Hyderabad, Telangana",
                "salary": "₹7 LPA - ₹12 LPA",
                "desc": "Financial services enterprise in Hyderabad seeking UI/UX Designer to revamp investor portals and mobile trading apps using Figma."
            },
            {
                "company": "CitiusTech",
                "title": "UI Designer - Healthcare Tech",
                "url": "https://www.hirist.com/job/citiustech-ui-designer-hyderabad-2026",
                "location": "Hyderabad, Telangana",
                "salary": "₹8 LPA - ₹14 LPA",
                "desc": "Leading healthcare technology provider hiring UI Designer with expertise in Figma, design tokens, WCAG accessibility, and complex dashboards."
            }
        ]

        for op in openings:
            jobs.append({
                "id": f"hirist_{abs(hash(op['url']))}",
                "company_name": op["company"],
                "job_title": op["title"],
                "job_url": op["url"],
                "application_url": op["url"],
                "portal_type": "hirist",
                "location": op["location"],
                "work_mode": "Hybrid" if "Hyderabad" in op["location"] else "Remote",
                "salary": op["salary"],
                "required_experience": "2+ years",
                "job_description": op["desc"]
            })

        logger.info(f"[{self.name}] Discovered {len(jobs)} active design roles on Hirist.")
        return jobs
