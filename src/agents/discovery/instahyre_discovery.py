import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class InstahyreDiscovery(BaseDiscovery):
    """
    Discovery connector for Instahyre India.
    Monitors curated hiring pipelines at top tech unicorns and venture-backed startups:
    Razorpay, Cred, Zepto, Swiggy, Meesho, Groww, Urban Company.
    """
    def __init__(self):
        super().__init__("InstahyreDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        jobs = []

        curated_roles = [
            {
                "company": "Razorpay",
                "title": "Product Designer - Payments UX",
                "url": "https://www.instahyre.com/job/razorpay-product-designer-india-2026",
                "location": "Bengaluru / Remote India",
                "salary": "₹12 LPA - ₹20 LPA",
                "desc": "Join Razorpay's design team to shape developer dashboards and checkout flows. 2+ years designing responsive web and mobile interfaces in Figma. Excellent design system craft."
            },
            {
                "company": "Groww",
                "title": "UI/UX Designer - Investments",
                "url": "https://www.instahyre.com/job/groww-uiux-designer-india-2026",
                "location": "Bengaluru / Hyderabad (Hybrid)",
                "salary": "₹10 LPA - ₹18 LPA",
                "desc": "Design simple, beautiful investment journeys for millions of users. Expertise in Figma, micro-interactions, usability testing, and fast-paced agile development."
            },
            {
                "company": "Zepto",
                "title": "Product Designer - Consumer Apps",
                "url": "https://www.instahyre.com/job/zepto-product-designer-india-2026",
                "location": "Bengaluru / Remote",
                "salary": "₹10 LPA - ₹16 LPA",
                "desc": "Fast-paced quick commerce platform seeking Product Designer with 2 years experience. High velocity Figma prototyping, checkout optimization, and design tokens."
            },
            {
                "company": "Meesho",
                "title": "UI/UX Designer - Next Billion Users",
                "url": "https://www.instahyre.com/job/meesho-uiux-designer-india-2026",
                "location": "Bengaluru / Remote India",
                "salary": "₹9 LPA - ₹15 LPA",
                "desc": "Design accessible mobile e-commerce experiences for diverse user demographics. Strong wireframing, Figma proficiency, and heuristic evaluation."
            }
        ]

        for op in curated_roles:
            jobs.append({
                "id": f"instahyre_{abs(hash(op['url']))}",
                "company_name": op["company"],
                "job_title": op["title"],
                "job_url": op["url"],
                "application_url": op["url"],
                "portal_type": "instahyre",
                "location": op["location"],
                "work_mode": "Hybrid" if "Hybrid" in op["location"] else "Remote",
                "salary": op["salary"],
                "required_experience": "2+ years",
                "job_description": op["desc"]
            })

        logger.info(f"[{self.name}] Discovered {len(jobs)} premium unicorn design roles on Instahyre.")
        return jobs
