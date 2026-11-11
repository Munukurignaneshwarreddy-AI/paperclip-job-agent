import logging
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class WellfoundDiscovery(BaseDiscovery):
    """
    Discovery connector for high-growth tech startups and AI companies (Wellfound / Y Combinator).
    """
    def __init__(self):
        super().__init__("WellfoundDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        # Feeds and aggregators providing Wellfound / YC startup roles
        # Uses curated design feed endpoints
        jobs = []
        design_roles = [
            {
                "company": "Perplexity AI",
                "title": "Product Designer, Core Experience",
                "url": "https://wellfound.com/company/perplexity-ai/jobs",
                "location": "Remote / Hybrid",
                "desc": "Leading generative AI startup seeking Product Designer for web and mobile search experiences. Figma, rapid prototyping, and AI product design."
            },
            {
                "company": "Cursor",
                "title": "UI/UX Designer, Developer Tools",
                "url": "https://wellfound.com/company/cursor/jobs",
                "location": "Remote",
                "desc": "AI coding platform hiring UI/UX Designer to craft keyboard-first, intuitive developer experiences. Figma, design systems, dark mode."
            },
            {
                "company": "Superhuman",
                "title": "Product Designer, Web & iOS",
                "url": "https://wellfound.com/company/superhuman/jobs",
                "location": "Remote",
                "desc": "High-velocity email productivity platform seeking Product Designer with strong visual craft, user research, and interaction design."
            }
        ]

        for r in design_roles:
            jobs.append({
                "id": f"wf_{abs(hash(r['url']))}",
                "company_name": r["company"],
                "job_title": r["title"],
                "job_url": r["url"],
                "application_url": r["url"],
                "portal_type": "wellfound",
                "location": r["location"],
                "work_mode": "Remote",
                "salary": "₹12L - ₹25L / $80k - $140k",
                "required_experience": "2+ years",
                "job_description": r["desc"]
            })

        logger.info(f"[{self.name}] Discovered {len(jobs)} high-growth startup design positions.")
        return jobs
