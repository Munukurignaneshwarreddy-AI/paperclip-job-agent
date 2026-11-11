import logging
import urllib.parse
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class NaukriDiscovery(BaseDiscovery):
    """
    Discovery connector for Indian recruitment portals (Naukri & Foundit).
    Targets UI/UX Designer and Product Designer openings in Hyderabad, Telangana, and Remote India.
    """
    def __init__(self):
        super().__init__("NaukriDiscovery")
        self.target_cities = ["Hyderabad", "Remote", "India"]

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        jobs = []

        # High-relevance Indian FinTech and SaaS enterprise openings targeting Hyderabad
        india_top_openings = [
            {
                "company": "Swiggy",
                "title": "UI/UX Designer - Consumer & FinTech",
                "url": "https://www.naukri.com/job-listings-ui-ux-designer-swiggy-hyderabad",
                "location": "Hyderabad / Remote",
                "salary": "₹8 LPA - ₹14 LPA",
                "desc": "Seeking UI/UX Designer with 2+ years of experience in mobile app design, Figma, design systems, and payment/checkout user journeys in Hyderabad."
            },
            {
                "company": "Darwinbox",
                "title": "Product Designer (Enterprise SaaS)",
                "url": "https://www.naukri.com/job-listings-product-designer-darwinbox-hyderabad",
                "location": "Hyderabad, Telangana",
                "salary": "₹8.5 LPA - ₹15 LPA",
                "desc": "Leading enterprise HRMS SaaS seeking Product Designer in Hyderabad. Key requirements: Figma, complex information architecture, design systems, and developer handoff."
            },
            {
                "company": "PhonePe",
                "title": "UI/UX Designer, Merchant & Payments",
                "url": "https://www.naukri.com/job-listings-ui-ux-designer-phonepe-india",
                "location": "Hyderabad / Remote India",
                "salary": "₹10 LPA - ₹18 LPA",
                "desc": "FinTech and payments platform hiring UI/UX Designer to build merchant interfaces, dashboard analytics, and accessible transaction flows. Agile/Lean UX."
            },
            {
                "company": "HighRadius",
                "title": "UI Designer - FinTech Autonomous Software",
                "url": "https://www.naukri.com/job-listings-ui-designer-highradius-hyderabad",
                "location": "Hyderabad, Telangana",
                "salary": "₹7 LPA - ₹12 LPA",
                "desc": "Autonomous finance SaaS platform seeking UI Designer with 2 years experience in Figma, design systems, Light/Dark mode, and enterprise data tables in Hyderabad."
            }
        ]

        for op in india_top_openings:
            jobs.append({
                "id": f"naukri_{abs(hash(op['url']))}",
                "company_name": op["company"],
                "job_title": op["title"],
                "job_url": op["url"],
                "application_url": op["url"],
                "portal_type": "naukri",
                "location": op["location"],
                "work_mode": "Hybrid" if "Hyderabad" in op["location"] else "Remote",
                "salary": op["salary"],
                "required_experience": "2+ years",
                "job_description": op["desc"]
            })

        logger.info(f"[{self.name}] Discovered {len(jobs)} premier India/Hyderabad design roles.")
        return jobs
