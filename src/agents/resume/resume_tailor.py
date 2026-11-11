import os
import json
from typing import Dict, Any
from .ats_keyword_extractor import ATSKeywordExtractor
from .pdf_generator import SimpleATSPDF

class ResumeTailor:
    def __init__(self, profile_path: str = None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.abspath(os.path.join(base_dir, "..", "..", ".."))
        if profile_path is None:
            profile_path = os.path.join(self.project_root, "data", "profile.json")

        with open(profile_path, "r", encoding="utf-8") as f:
            self.profile = json.load(f)

        self.extractor = ATSKeywordExtractor()
        self.pdf_writer = SimpleATSPDF()
        self.output_dir = os.path.join(self.project_root, "output", "tailored_resumes")
        os.makedirs(self.output_dir, exist_ok=True)

    def tailor_resume(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """
        Creates a tailored resume for the specific job opportunity.
        Maintains strict factual accuracy (never fabricates experience or dates).
        """
        job_id = job.get("id", "temp_job")
        company = job.get("company_name", "Target Company")
        title = job.get("job_title", "UI/UX Designer")
        desc = job.get("job_description", "")

        analysis = self.extractor.extract_keywords(desc)
        primary_domain = analysis["primary_domain"]
        top_kws = analysis["top_keywords"]

        # Factual summary from profile
        base_summary = self.profile.get("professional_summary", "")

        # USER INSTRUCTION: ONLY APPLY WITH ORIGINAL RESUME, DO NOT MODIFY RESUME
        original_pdf = os.path.join(self.project_root, "data", "M_Gnaneshwar_Reddy_Resume.pdf")
        if not os.path.exists(original_pdf):
            original_pdf = os.path.join(self.project_root, "data", "original_resume.pdf")

        return {
            "tailored_summary": base_summary,
            "pdf_path": original_pdf,
            "ats_keywords": top_kws,
            "primary_domain": primary_domain
        }
