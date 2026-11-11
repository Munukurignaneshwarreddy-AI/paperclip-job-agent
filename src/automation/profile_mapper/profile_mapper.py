import os
import json
from typing import Dict, Any, Optional

class ProfileMapper:
    """
    Maps profile.json candidate information to standard ATS form inputs.
    """
    def __init__(self, profile_path: str = None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(base_dir, "..", "..", ".."))
        if profile_path is None:
            profile_path = os.path.join(project_root, "data", "profile.json")

        with open(profile_path, "r", encoding="utf-8") as f:
            self.profile = json.load(f)

    def get_field_value(self, field_type: str) -> Optional[str]:
        p = self.profile
        pd = p.get("personal_details", {})
        op = p.get("online_presence", {})
        wa = p.get("work_authorization", {})
        ats = p.get("standard_ats_answers", {})

        mapping = {
            "first_name": pd.get("first_name", "Gnaneshwar"),
            "last_name": pd.get("last_name", "Reddy"),
            "full_name": pd.get("display_name", "M. Gnaneshwar Reddy"),
            "email": pd.get("email", "munukurignaneshwarreddy@gmail.com"),
            "phone": pd.get("phone", "+918919599456"),
            "location": f"{pd.get('city')}, {pd.get('country')}",
            "city": pd.get("city", "Hyderabad"),
            "country": pd.get("country", "India"),
            "linkedin": op.get("linkedin", ""),
            "portfolio": op.get("portfolio", ""),
            "website": op.get("portfolio", ""),
            "notice_period": wa.get("notice_period_text", "15 days"),
            "current_salary": ats.get("current_salary", "₹6 LPA"),
            "desired_salary": ats.get("desired_salary", "₹8.5 LPA"),
            "authorized_in_india": "Yes" if wa.get("authorized_in_india") else "No",
            "sponsorship_required": "Yes" if wa.get("overseas_visa_sponsorship_required") else "No",
            "gender": ats.get("gender", "Male"),
            "race_ethnicity": ats.get("race_ethnicity", "Prefer not to disclose"),
            "veteran_status": ats.get("veteran_status", "No"),
            "disability_status": ats.get("disability_status", "No")
        }

        return mapping.get(field_type)

    def get_summary(self) -> str:
        return self.profile.get("professional_summary", "")
