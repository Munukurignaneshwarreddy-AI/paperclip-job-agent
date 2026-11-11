import os
import logging
from typing import Optional, Tuple
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page

logger = logging.getLogger(__name__)

class BrowserManager:
    def __init__(self, headless: bool = True, timeout_ms: int = 30000):
        self.headless = headless
        self.timeout_ms = timeout_ms
        self.user_agent = (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        self._playwright = None
        self._browser = None

    def create_page(self) -> Tuple[BrowserContext, Page]:
        if not self._playwright:
            self._playwright = sync_playwright().start()
        if not self._browser:
            self._browser = self._playwright.chromium.launch(
                headless=self.headless,
                args=["--disable-blink-features=AutomationControlled"]
            )

        context = self._browser.new_context(
            user_agent=self.user_agent,
            viewport={"width": 1280, "height": 800}
        )
        page = context.new_page()
        page.set_default_timeout(self.timeout_ms)
        return context, page

    def capture_screenshot(self, page: Page, filepath: str) -> str:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        page.screenshot(path=filepath, full_page=True)
        logger.info(f"Screenshot saved to: {filepath}")
        return filepath

    def close(self):
        if self._browser:
            self._browser.close()
            self._browser = None
        if self._playwright:
            self._playwright.stop()
            self._playwright = None
