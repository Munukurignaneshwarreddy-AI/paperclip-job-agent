import os
import time
import logging
from typing import Dict, Any
from playwright.sync_api import Page
from ..base_adapter import BaseAdapter
from ...profile_mapper.profile_mapper import ProfileMapper

logger = logging.getLogger(__name__)

class GreenhouseAdapter(BaseAdapter):
    def __init__(self, profile_mapper: ProfileMapper):
        super().__init__(profile_mapper)

    def can_handle(self, url: str) -> bool:
        u = url.lower()
        return "greenhouse.io" in u or "gh_jid" in u or "boards.greenhouse" in u

    def fill_application(self, page: Page, job: Dict[str, Any], resume_path: str) -> Dict[str, Any]:
        filled_fields = {}
        missing_fields = []

        logger.info(f"[GreenhouseAdapter] Filling form for {job.get('job_title')} @ {job.get('company_name')}")

        # 1. First & Last Name
        first_input = page.query_selector("input#first_name, input[name='first_name']")
        if first_input:
            first_val = self.mapper.get_field_value("first_name")
            first_input.fill(first_val)
            filled_fields["first_name"] = first_val

        last_input = page.query_selector("input#last_name, input[name='last_name']")
        if last_input:
            last_val = self.mapper.get_field_value("last_name")
            last_input.fill(last_val)
            filled_fields["last_name"] = last_val

        # 2. Email
        email_input = page.query_selector("input#email, input[name='email']")
        if email_input:
            email_val = self.mapper.get_field_value("email")
            email_input.fill(email_val)
            filled_fields["email"] = email_val

        # 3. Phone
        phone_input = page.query_selector("input#phone, input[name='phone']")
        if phone_input:
            phone_val = self.mapper.get_field_value("phone")
            phone_input.fill(phone_val)
            filled_fields["phone"] = phone_val

        # 4. Resume Attachment
        resume_input = page.query_selector("input[type='file'][id*='resume'], input[type='file']")
        if resume_input and os.path.exists(resume_path):
            resume_input.set_input_files(resume_path)
            filled_fields["resume_file"] = os.path.basename(resume_path)

        # 5. LinkedIn & Portfolio
        linkedin_input = page.query_selector("input[id*='linkedin'], input[name*='linkedin'], input[placeholder*='LinkedIn']")
        if linkedin_input:
            li_val = self.mapper.get_field_value("linkedin")
            linkedin_input.fill(li_val)
            filled_fields["linkedin"] = li_val

        portfolio_input = page.query_selector("input[id*='portfolio'], input[name*='portfolio'], input[id*='website']")
        if portfolio_input:
            port_val = self.mapper.get_field_value("portfolio")
            portfolio_input.fill(port_val)
            filled_fields["portfolio"] = port_val

        # 6. Notice Period & Salary if present
        notice_input = page.query_selector("input[id*='notice'], input[name*='notice']")
        if notice_input:
            notice_val = self.mapper.get_field_value("notice_period")
            notice_input.fill(notice_val)
            filled_fields["notice_period"] = notice_val

        salary_input = page.query_selector("input[id*='salary'], input[name*='salary']")
        if salary_input:
            sal_val = self.mapper.get_field_value("desired_salary")
            salary_input.fill(sal_val)
            filled_fields["desired_salary"] = sal_val

        return {
            "status": "DRAFT_FILLED",
            "filled_fields": filled_fields,
            "missing_fields": missing_fields,
            "resume_attached": bool(filled_fields.get("resume_file"))
        }
