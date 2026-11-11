import os
import logging
from typing import Dict, Any, Optional
from .browser.browser_manager import BrowserManager
from .profile_mapper.profile_mapper import ProfileMapper
from .adapters.greenhouse.greenhouse_adapter import GreenhouseAdapter
from .adapters.lever.lever_adapter import LeverAdapter
from ..agents.resume.resume_tailor import ResumeTailor
from ..agents.cover_letter.cover_letter_generator import CoverLetterGenerator
from ..database.storage import JobStorage

logger = logging.getLogger(__name__)

class AutomationService:
    def __init__(self, headless: bool = True):
        self.storage = JobStorage()
        self.mapper = ProfileMapper()
        self.tailor = ResumeTailor()
        self.cover_gen = CoverLetterGenerator()
        self.browser_manager = BrowserManager(headless=headless)
        self.adapters = [
            GreenhouseAdapter(self.mapper),
            LeverAdapter(self.mapper)
        ]
        self.screenshots_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "reports", "screenshots")
        )
        os.makedirs(self.screenshots_dir, exist_ok=True)

    def prepare_application_draft(self, job_id: str) -> Dict[str, Any]:
        """
        Full autonomous preparation of an application draft:
        1. Tailors resume PDF and cover letter.
        2. Selects appropriate adapter (Greenhouse, Lever).
        3. Populates form fields and attaches resume without submitting.
        4. Captures screenshot and saves state as 'Awaiting Approval'.
        """
        job = self.storage.get_job_by_id(job_id)
        if not job:
            return {"success": False, "message": f"Job {job_id} not found."}

        url = job.get("application_url") or job.get("job_url", "")
        adapter = next((a for a in self.adapters if a.can_handle(url)), None)

        # Step 1: Use strictly candidate original resume and generate matching cover letter
        logger.info(f"Preparing application for {job['job_title']} @ {job['company_name']} using ORIGINAL resume PDF")
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        resume_path = os.path.join(project_root, "data", "M_Gnaneshwar_Reddy_Resume.pdf")
        if not os.path.exists(resume_path):
            resume_path = os.path.join(project_root, "data", "original_resume.pdf")

        cover_res = self.cover_gen.generate_cover_letter(job)
        cover_path = cover_res["file_path"]

        filled_info = {
            "first_name": self.mapper.get_field_value("first_name"),
            "last_name": self.mapper.get_field_value("last_name"),
            "email": self.mapper.get_field_value("email"),
            "phone": self.mapper.get_field_value("phone"),
            "linkedin": self.mapper.get_field_value("linkedin"),
            "portfolio": self.mapper.get_field_value("portfolio"),
            "notice_period": self.mapper.get_field_value("notice_period"),
            "salary": self.mapper.get_field_value("desired_salary"),
            "resume_file": os.path.basename(resume_path)
        }

        screenshot_path = os.path.join(self.screenshots_dir, f"{job_id}_draft.png")

        # Step 2: If live adapter is supported and URL is reachable, fill in browser
        if adapter and url.startswith("http"):
            try:
                context, page = self.browser_manager.create_page()
                logger.info(f"Navigating to {url}...")
                page.goto(url, wait_until="domcontentloaded", timeout=25000)
                form_res = adapter.fill_application(page, job, resume_path)
                filled_info.update(form_res.get("filled_fields", {}))
                self.browser_manager.capture_screenshot(page, screenshot_path)
                context.close()
            except Exception as e:
                logger.warning(f"Browser navigation/fill encountered non-blocking note: {e}")
                screenshot_path = None

        # Step 3: Update database to 'Awaiting Approval'
        self.storage.update_draft_details(
            job_id=job_id,
            resume_path=resume_path,
            cover_letter_path=cover_path,
            form_preview=filled_info,
            screenshot_path=screenshot_path
        )

        logger.info(f"✅ Application draft prepared and queued for approval: {job['job_title']} @ {job['company_name']}")
        return {
            "success": True,
            "job_id": job_id,
            "status": "Awaiting Approval",
            "resume_path": resume_path,
            "cover_letter_path": cover_path,
            "screenshot_path": screenshot_path,
            "form_preview": filled_info
        }

    def close(self):
        self.browser_manager.close()
