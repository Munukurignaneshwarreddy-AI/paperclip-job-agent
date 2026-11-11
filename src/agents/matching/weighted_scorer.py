import os
import json
import re
from typing import Dict, Any, List, Tuple

class WeightedScorer:
    """
    6-Dimension Job Matching Engine for Gnaneshwar Munukuri Reddy
    Weights:
      1. Skills Match: 30%
      2. Experience Match: 20%
      3. Responsibilities Match: 20%
      4. Location & Work Mode: 10%
      5. Compensation: 10%
      6. Industry Relevance: 10%
    """
    def __init__(self, profile_path: str = None, preferences_path: str = None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(base_dir, "..", "..", ".."))
        if profile_path is None:
            profile_path = os.path.join(project_root, "data", "profile.json")
        if preferences_path is None:
            preferences_path = os.path.join(project_root, "data", "job_preferences.json")

        with open(profile_path, "r", encoding="utf-8") as f:
            self.profile = json.load(f)
        with open(preferences_path, "r", encoding="utf-8") as f:
            self.prefs = json.load(f)

        self.candidate_skills = self._flatten_skills()
        self.candidate_years = float(self.profile.get("current_employment", {}).get("experience_years_numeric", 2.0))
        self.blacklist_companies = [c.lower() for c in self.prefs.get("blacklist", {}).get("companies", [])]
        self.blacklist_titles = [t.lower() for t in self.prefs.get("blacklist", {}).get("titles", [])]

    def _flatten_skills(self) -> List[str]:
        skills = []
        skills_dict = self.profile.get("skills", {})
        for cat, items in skills_dict.items():
            if isinstance(items, list):
                skills.extend([i.lower() for i in items])
        return list(set(skills))

    def is_blacklisted(self, company: str, title: str) -> Tuple[bool, str]:
        c_lower = company.lower()
        for b_comp in self.blacklist_companies:
            if b_comp in c_lower or c_lower in b_comp:
                return True, f"Company '{company}' is blacklisted (current employer)."

        t_lower = title.lower()
        for b_title in self.blacklist_titles:
            if re.search(r'\b' + re.escape(b_title) + r'\b', t_lower):
                return True, f"Job title '{title}' matches excluded leadership or engineering role ('{b_title}')."

        return False, ""

    def score_job(self, job: Dict[str, Any]) -> Dict[str, Any]:
        company = job.get("company_name", "")
        title = job.get("job_title", "")
        desc = (job.get("job_description", "") + " " + title).lower()

        blacklisted, reason = self.is_blacklisted(company, title)
        if blacklisted:
            return {
                "match_score": 0,
                "match_tier": "Low Match",
                "match_explanation": f"Blacklisted: {reason}",
                "match_breakdown": {
                    "skills_match": 0,
                    "experience_match": 0,
                    "responsibilities_match": 0,
                    "location_work_mode": 0,
                    "compensation": 0,
                    "industry_relevance": 0
                },
                "missing_qualifications": "Blacklisted company or excluded job domain"
            }

        # 1. Skills Match (30%)
        # Core UI/UX design tools, Figma, Design Systems, Wireframing, AI tools
        high_value_skills = [
            "figma", "design system", "component library", "wireframing", "prototyping",
            "user research", "usability testing", "information architecture", "light and dark mode",
            "figma ai", "chatgpt", "claude", "responsive design", "mobile app design", "agile", "lean ux"
        ]
        found_skills = []
        missing_skills = []
        for s in high_value_skills:
            if s in desc:
                found_skills.append(s)
            else:
                missing_skills.append(s)

        skills_ratio = len(found_skills) / max(len(high_value_skills) * 0.5, 1.0)
        skills_score = min(skills_ratio * 30.0, 30.0)

        # 2. Experience Match (20%)
        # Candidate has 2+ years. 1-3 or 2-4 years gets full points.
        # "Do not automatically reject roles requiring slightly more than two years if the responsibilities are suitable."
        exp_score = 20.0
        exp_matches = re.findall(r'(\d+)\+?\s*(?:-\s*(\d+))?\s*(?:years|yrs)', desc)
        if exp_matches:
            try:
                min_exp = int(exp_matches[0][0])
                if min_exp <= 2:
                    exp_score = 20.0
                elif min_exp <= 4:
                    exp_score = 18.0  # Slightly more than 2 years is very well accepted
                elif min_exp <= 5:
                    exp_score = 12.0
                else:
                    exp_score = 5.0
            except Exception:
                exp_score = 18.0

        # 3. Responsibilities Match (20%)
        # User journeys, task flows, stakeholder meetings, developer handoff
        resp_keywords = [
            "user journey", "task flow", "stakeholder", "handoff", "cross-functional",
            "interaction design", "user persona", "problem solving", "visual design"
        ]
        found_resp = [r for r in resp_keywords if r in desc]
        resp_score = min((len(found_resp) / max(len(resp_keywords) * 0.4, 1.0)) * 20.0, 20.0)

        # 4. Location & Work Mode (10%)
        # Preferred: Hyderabad, Remote (10/10), Hybrid India (9/10), Onsite India (7/10)
        loc = (job.get("location", "") + " " + job.get("work_mode", "")).lower()
        if "remote" in loc or "anywhere" in loc or "worldwide" in loc:
            loc_score = 10.0
        elif "hyderabad" in loc:
            loc_score = 10.0
        elif "india" in loc or "bangalore" in loc or "bengaluru" in loc or "mumbai" in loc or "pune" in loc or "gurgaon" in loc or "delhi" in loc:
            loc_score = 9.0  # Open to relocating anywhere in India
        else:
            loc_score = 7.0

        # 5. Compensation (10%)
        # Current 6 LPA, Expected 8.5 LPA
        comp_score = 10.0
        salary_str = job.get("salary", "").lower()
        if "unpaid" in salary_str or "volunteer" in salary_str:
            comp_score = 0.0

        # 6. Industry Relevance (10%)
        # FinTech, AI & SaaS, Enterprise Software, Banking & Payment Solutions, E-commerce
        target_industries = [
            "fintech", "banking", "payment", "saas", "enterprise", "ai", "artificial intelligence",
            "e-commerce", "b2b", "digital product", "platform"
        ]
        found_ind = [ind for ind in target_industries if ind in desc]
        ind_score = 10.0 if found_ind else 7.0

        total_score = round(skills_score + exp_score + resp_score + loc_score + comp_score + ind_score)
        total_score = max(0, min(100, total_score))

        # Classification Tiers
        if total_score >= 85:
            tier = "Excellent Match"
        elif total_score >= 70:
            tier = "Good Match"
        elif total_score >= 55:
            tier = "Possible Match"
        else:
            tier = "Low Match"

        explanation = f"Matched {len(found_skills)} core skills ({', '.join(found_skills[:4])}) with strong role alignment for {title}."

        missing_qual = ""
        if missing_skills and total_score < 85:
            missing_qual = f"Key skills to highlight: {', '.join(missing_skills[:3])}"

        return {
            "match_score": total_score,
            "match_tier": tier,
            "match_explanation": explanation,
            "match_breakdown": {
                "skills_match": round(skills_score, 1),
                "experience_match": round(exp_score, 1),
                "responsibilities_match": round(resp_score, 1),
                "location_work_mode": round(loc_score, 1),
                "compensation": round(comp_score, 1),
                "industry_relevance": round(ind_score, 1)
            },
            "missing_qualifications": missing_qual
        }
