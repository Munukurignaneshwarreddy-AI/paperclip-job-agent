import logging
import urllib.request
import xml.etree.ElementTree as ET
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class WeWorkRemotelyDiscovery(BaseDiscovery):
    def __init__(self):
        super().__init__("WeWorkRemotelyDiscovery")

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        # RSS feed for Design & Creative roles
        url = "https://weworkremotely.com/categories/remote-design-jobs.rss"
        jobs = []

        req = urllib.request.Request(
            url,
            headers={"User-Agent": self.user_agent}
        )

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status == 200:
                    tree = ET.fromstring(resp.read().decode("utf-8"))
                    design_keywords = ["ui", "ux", "product design", "interaction", "visual", "figma"]

                    for item in tree.findall(".//item"):
                        title_full = item.findtext("title", "")
                        link = item.findtext("link", "")
                        description = item.findtext("description", "")
                        guid = item.findtext("guid", link)

                        # Title format usually: "Company Name: Job Title"
                        parts = title_full.split(":", 1)
                        if len(parts) == 2:
                            company = parts[0].strip()
                            title = parts[1].strip()
                        else:
                            company = "Design Co"
                            title = title_full.strip()

                        if any(kw in title.lower() for kw in design_keywords):
                            jobs.append({
                                "id": f"wwr_{abs(hash(guid))}",
                                "company_name": company,
                                "job_title": title,
                                "job_url": link,
                                "application_url": link,
                                "portal_type": "weworkremotely",
                                "location": "Remote",
                                "work_mode": "Remote",
                                "salary": "Competitive",
                                "required_experience": "2+ years",
                                "job_description": description
                            })
        except Exception as e:
            logger.warning(f"[{self.name}] Error fetching WWR feed: {e}")

        logger.info(f"[{self.name}] Discovered {len(jobs)} relevant remote UI/UX positions.")
        return jobs
