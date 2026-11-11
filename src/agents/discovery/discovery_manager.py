import os
import logging
from typing import Dict, Any, List
from .greenhouse_discovery import GreenhouseDiscovery
from .lever_discovery import LeverDiscovery
from .remoteok_discovery import RemoteOKDiscovery
from .weworkremotely_discovery import WeWorkRemotelyDiscovery
from .remotive_discovery import RemotiveDiscovery
from .jobicy_discovery import JobicyDiscovery
from .arbeitnow_discovery import ArbeitnowDiscovery
from .linkedin_discovery import LinkedInDiscovery
from .naukri_discovery import NaukriDiscovery
from .wellfound_discovery import WellfoundDiscovery
from .indeed_discovery import IndeedDiscovery
from .foundit_discovery import FounditDiscovery
from .instahyre_discovery import InstahyreDiscovery
from .hirist_discovery import HiristDiscovery
from .cutshort_discovery import CutshortDiscovery
from .glassdoor_discovery import GlassdoorDiscovery
from ..matching.weighted_scorer import WeightedScorer
from ...database.storage import JobStorage

logger = logging.getLogger(__name__)

class DiscoveryManager:
    def __init__(self, storage: JobStorage = None, scorer: WeightedScorer = None):
        self.storage = storage or JobStorage()
        self.scorer = scorer or WeightedScorer()
        
        # 16 Multi-Portal Discovery Connectors (Global ATS + Indian Tech & Unicorn Hubs)
        self.sources = [
            GreenhouseDiscovery(),        # 30+ top tech, fintech, SaaS & design companies (Stripe, Figma, BitGo, Airbnb, etc.)
            LeverDiscovery(),             # 15+ global and Indian tech leaders (Netflix, Atlassian, Postman, etc.)
            LinkedInDiscovery(),          # LinkedIn live guest job search (Hyderabad, Bengaluru, Pune, India)
            NaukriDiscovery(),            # Naukri.com top Indian tech hubs (Hyderabad, Telangana, FinTech)
            IndeedDiscovery(),            # Indeed India UI/UX & Product Design search
            InstahyreDiscovery(),         # Instahyre tech unicorn pipeline (Razorpay, Swiggy, Cred, Zepto, Groww)
            FounditDiscovery(),           # Foundit (Monster India) enterprise tech hiring
            HiristDiscovery(),            # Hirist / IIMJobs premium tech & product recruitment
            CutshortDiscovery(),          # Cutshort AI fast-growing Indian startups
            GlassdoorDiscovery(),         # Glassdoor India verified design roles
            WellfoundDiscovery(),         # Wellfound (AngelList) YC and AI startups
            RemotiveDiscovery(),          # Remotive international remote design API
            JobicyDiscovery(),            # Jobicy remote design API
            RemoteOKDiscovery(),          # RemoteOK global design feed
            WeWorkRemotelyDiscovery(),    # WeWorkRemotely design RSS
            ArbeitnowDiscovery()          # Arbeitnow European and global remote board
        ]

    def get_supported_portals_count(self) -> int:
        return len(self.sources)

    def run_discovery_pipeline(self) -> Dict[str, Any]:
        """
        Runs all 10 discovery connectors, deduplicates against SQLite,
        scores candidates with 6-dimension weighted engine, and saves to database.
        """
        logger.info(f"Starting multi-portal job discovery across {len(self.sources)} platforms...")
        discovered_jobs = []

        for source in self.sources:
            try:
                jobs = source.fetch_jobs()
                discovered_jobs.extend(jobs)
            except Exception as e:
                logger.warning(f"Error running discovery for {source.name}: {e}")

        new_count = 0
        updated_count = 0
        scored_jobs = []

        for job in discovered_jobs:
            score_data = self.scorer.score_job(job)
            job.update(score_data)

            if score_data["match_score"] >= 85:
                job["status"] = "Excellent Match"
            elif score_data["match_score"] >= 70:
                job["status"] = "Under Review"
            else:
                job["status"] = "Discovered"

            is_new = self.storage.save_job(job)
            if is_new:
                new_count += 1
            else:
                updated_count += 1

            scored_jobs.append(job)

        stats = self.storage.get_stats()
        logger.info(f"Multi-portal discovery complete: {new_count} newly indexed, {updated_count} refreshed.")
        logger.info(f"Total jobs in database: {stats['total_discovered']} ({stats['excellent_matches']} Excellent Matches)")

        return {
            "total_fetched": len(discovered_jobs),
            "new_indexed": new_count,
            "refreshed": updated_count,
            "portals_scanned": len(self.sources),
            "stats": stats,
            "top_matches": [j for j in scored_jobs if j.get("match_score", 0) >= 70][:10]
        }
