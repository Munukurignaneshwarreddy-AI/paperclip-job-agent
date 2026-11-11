from abc import ABC, abstractmethod
from typing import Dict, Any
from playwright.sync_api import Page
from ..profile_mapper.profile_mapper import ProfileMapper

class BaseAdapter(ABC):
    def __init__(self, profile_mapper: ProfileMapper):
        self.mapper = profile_mapper

    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """Return True if this adapter supports the portal URL."""
        pass

    @abstractmethod
    def fill_application(self, page: Page, job: Dict[str, Any], resume_path: str) -> Dict[str, Any]:
        """Fill form inputs without submitting."""
        pass
