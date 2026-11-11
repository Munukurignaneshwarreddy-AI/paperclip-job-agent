import logging
import urllib.request
import json
from abc import ABC, abstractmethod
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class BaseDiscovery(ABC):
    def __init__(self, name: str):
        self.name = name
        self.user_agent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

    @abstractmethod
    def fetch_jobs(self) -> List[Dict[str, Any]]:
        """Fetch raw job records from source."""
        pass

    def _get_json(self, url: str, timeout: int = 15) -> Any:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.user_agent,
                "Accept": "application/json"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                if response.status == 200:
                    data = response.read().decode("utf-8")
                    return json.loads(data)
        except Exception as e:
            logger.warning(f"[{self.name}] Error fetching {url}: {e}")
        return None
