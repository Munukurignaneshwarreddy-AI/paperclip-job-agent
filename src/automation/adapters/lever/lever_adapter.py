import os
import time
import logging
from typing import Dict, Any
from playwright.sync_api import Page
from ..base_adapter import BaseAdapter
from ...profile_mapper.profile_mapper import ProfileMapper

logger = logging.getLogger(__name__)

class LeverAdapter(BaseAdapter):
    def __init__(self, profile_mapper: ProfileMapper):
        super().__init__(profile_mapper)

    def can_handle(self, url: str) -> bool:
        return "lever.co" in url.lower() or "jobs.lever.co" in url.lower()

    def fill_application(self, page: Page, job: Dict[str, Any], resume_path: str) -> Dict[str, Any]:
        filled_fields = {}
        missing_fields = []

        logger.info(f"[LeverAdapter] Filling form for {job.get('job_title')} @ {job.get('company_name')}")

        # 1. Full Name
        name_input = page.query_selector("input[name='name']")
        if name_input:
            name_val = self.mapper.get_field_value("full_name")
            name_input.fill(name_val)
            filled_fields["full_name"] = name_val

        # 2. Email
        email_input = page.query_selector("input[name='email']")
        if email_input:
            email_val = self.mapper.get_field_value("email")
            email_input.fill(email_val)
            filled_fields["email"] = email_val

        # 3. Phone
        phone_input = page.query_selector("input[name='phone']")
        if phone_input:
            phone_val = self.mapper.get_field_value("phone")
            phone_input.fill(phone_val)
            filled_fields["phone"] = phone_val

        # 4. Location
        location_input = page.query_selector("input[name='location'], input[placeholder*='Location']")
        if location_input:
            loc_val = self.mapper.get_field_value("location")
            location_input.fill(loc_val)
            filled_fields["location"] = loc_val

        # 5. Resume Attachment
        resume_input = page.query_selector("input[type='file']")
        if resume_input and os.path.exists(resume_path):
            resume_input.set_input_files(resume_path)
            filled_fields["resume_file"] = os.path.basename(resume_path)

        # 6. Links (LinkedIn, Portfolio)
        linkedin_input = page.query_selector("input[name*='urls[LinkedIn]'], input[placeholder*='LinkedIn']")
        if linkedin_input:
            li_val = self.mapper.get_field_value("linkedin")
            linkedin_input.fill(li_val)
            filled_fields["linkedin"] = li_val

        portfolio_input = page.query_selector("input[name*='urls[Portfolio]'], input[name*='urls[Other]'], input[placeholder*='Portfolio']")
        if portfolio_input:
            port_val = self.mapper.get_field_value("portfolio")
            portfolio_input.fill(port_val)
            filled_fields["portfolio"] = port_val

        return {
            "status": "DRAFT_FILLED",
            "filled_fields": filled_fields,
            "missing_fields": missing_fields,
            "resume_attached": bool(filled_fields.get("resume_file"))
        }
