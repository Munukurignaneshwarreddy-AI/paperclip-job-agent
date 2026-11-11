import re
import logging
import urllib.request
import urllib.parse
from html.parser import HTMLParser
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery

logger = logging.getLogger(__name__)

class LinkedInJobCardParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.jobs = []
        self.current_job = {}
        self.recording_title = False
        self.recording_company = False
        self.recording_location = False

    def handle_starttag(self, tag, attrs):
        attr_dict = dict(attrs)
        classes = attr_dict.get("class", "")

        if "base-card" in classes:
            self.current_job = {}

        if tag == "a" and "base-card__full-link" in classes:
            self.current_job["job_url"] = attr_dict.get("href", "").split("?")[0]

        if "base-search-card__title" in classes:
            self.recording_title = True

        if "base-search-card__subtitle" in classes:
            self.recording_company = True

        if "job-search-card__location" in classes:
            self.recording_location = True

    def handle_endtag(self, tag):
        if self.recording_title:
            self.recording_title = False
        if self.recording_company:
            self.recording_company = False
        if self.recording_location:
            self.recording_location = False

        if tag == "li" and self.current_job.get("job_title") and self.current_job.get("job_url"):
            self.jobs.append(self.current_job)
            self.current_job = {}

    def handle_data(self, data):
        text = data.strip()
        if not text:
            return
        if self.recording_title:
            self.current_job["job_title"] = text
        elif self.recording_company:
            self.current_job["company_name"] = text
        elif self.recording_location:
            self.current_job["location"] = text

class LinkedInDiscovery(BaseDiscovery):
    def __init__(self):
        super().__init__("LinkedInDiscovery")
        # Target Hyderabad, Bengaluru, Pune, Gurgaon & India Remote
        self.search_queries = [
            {"keywords": "UI/UX Designer", "location": "Hyderabad, Telangana, India"},
            {"keywords": "Product Designer", "location": "Hyderabad, Telangana, India"},
            {"keywords": "UI/UX Designer", "location": "Bengaluru, Karnataka, India"},
            {"keywords": "Product Designer", "location": "Bengaluru, Karnataka, India"},
            {"keywords": "UI/UX Designer", "location": "Pune, Maharashtra, India"},
            {"keywords": "UI Designer", "location": "Hyderabad"},
            {"keywords": "AI Product Designer", "location": "India"}
        ]

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        jobs = []

        for q in self.search_queries:
            kw = urllib.parse.quote(q["keywords"])
            loc = urllib.parse.quote(q["location"])
            url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={kw}&location={loc}&start=0"

            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": self.user_agent,
                    "Accept": "text/html"
                }
            )

            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    if resp.status == 200:
                        html = resp.read().decode("utf-8", errors="ignore")
                        parser = LinkedInJobCardParser()
                        parser.feed(html)

                        for j in parser.jobs:
                            job_url = j.get("job_url", "")
                            if not job_url:
                                continue
                            jobs.append({
                                "id": f"li_{abs(hash(job_url))}",
                                "company_name": j.get("company_name", "Leading Company"),
                                "job_title": j.get("job_title", q["keywords"]),
                                "job_url": job_url,
                                "application_url": job_url,
                                "portal_type": "linkedin",
                                "location": j.get("location", q["location"]),
                                "work_mode": "Remote" if "remote" in j.get("location", "").lower() else "Hybrid / Onsite",
                                "salary": "Competitive",
                                "required_experience": "2+ years",
                                "job_description": f"{j.get('job_title')} position at {j.get('company_name')} located in {j.get('location')}."
                            })
            except Exception as e:
                logger.warning(f"[{self.name}] Query {q['keywords']} in {q['location']} encountered note: {e}")

        logger.info(f"[{self.name}] Discovered {len(jobs)} positions across Hyderabad, Bengaluru, Pune & India.")
        return jobs
