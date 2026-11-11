import os
import json
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class EmailDrafter:
    """
    Generates high-converting, personalized recruiter outreach emails and follow-ups.
    Strict Policy: DRAFT ONLY. The agent never sends emails directly;
    all drafts are saved to data/drafts/ for candidate review and manual dispatch.
    """
    def __init__(self, profile_path: str = None, drafts_dir: str = None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(base_dir, "..", "..", ".."))
        self.profile_path = profile_path or os.path.join(project_root, "data", "profile.json")
        self.drafts_dir = drafts_dir or os.path.join(project_root, "data", "drafts")
        os.makedirs(self.drafts_dir, exist_ok=True)
        self.profile = self._load_profile()

    def _load_profile(self) -> Dict[str, Any]:
        if os.path.exists(self.profile_path):
            with open(self.profile_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {
            "name": "M. Gnaneshwar Reddy",
            "email": "munukurignaneshwarreddy@gmail.com",
            "phone": "+91 89195 99456",
            "location": "Hyderabad, Telangana, India",
            "linkedin": "https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4",
            "portfolio": "https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4",
            "title": "UI/UX Designer & Product Designer",
            "total_experience_years": 2,
            "notice_period": "Immediate - 15 days"
        }

    def generate_drafts_for_job(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """
        Creates three tailored email drafts for a given job:
        1. Recruiter Direct Pitch
        2. Design Lead / Hiring Manager Pitch
        3. Application Follow-Up (Day 3-5)
        """
        company = job.get("company_name", "the team")
        title = job.get("job_title", "UI/UX Designer")
        job_url = job.get("job_url", "")
        job_id = job.get("id", "draft")

        candidate_name = self.profile.get("name", "M. Gnaneshwar Reddy")
        email = self.profile.get("email", "munukurignaneshwarreddy@gmail.com")
        phone = self.profile.get("phone", "+91 89195 99456")
        linkedin = self.profile.get("linkedin", "https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4")
        portfolio = self.profile.get("portfolio", linkedin)
        notice = self.profile.get("notice_period", "Immediate - 15 days")

        # 1. Recruiter Cold Pitch
        recruiter_subject = f"Application & Introduction: {title} - {candidate_name} (UI/UX Designer)"
        recruiter_body = f"""Hi {company} Recruiting Team,

I recently applied for the {title} role at {company} and wanted to reach out directly to express my strong enthusiasm.

I am a UI/UX & Product Designer with 2+ years of hands-on experience crafting high-fidelity design systems, mobile/web interfaces, and responsive user flows in Figma. In my recent work, I designed scalable component libraries that reduced front-end handoff time by 40% and improved task completion rates across enterprise SaaS and fintech platforms.

What excites me about {company} is your commitment to exceptional product craft and customer experience. I would love to bring my expertise in Figma design tokens, user research, and rapid prototyping to your design team.

Portfolio / LinkedIn: {portfolio}
Resume Attached: M_Gnaneshwar_Reddy_Resume.pdf
Availability: {notice}
Location: Hyderabad, India (Open to Remote / Hybrid / Relocation)

Looking forward to the opportunity to discuss how I can contribute to {company}'s design roadmap.

Warm regards,

{candidate_name}
UI/UX Designer | Product Designer
Email: {email}
Phone: {phone}
LinkedIn: {linkedin}
"""

        # 2. Design Lead Pitch
        lead_subject = f"{candidate_name} - UI/UX Designer interested in {company}'s Product Design team"
        lead_body = f"""Hi there,

I am reaching out as an admirer of {company}'s design and product direction. I noticed the open {title} position and wanted to connect directly with the design leadership.

Over the past 2+ years, I have specialized in bridging complex business requirements into intuitive UI/UX solutions. My core toolkit centers on:
- Advanced Figma component architecture (auto-layout, variants, design tokens, interactive components)
- End-to-end design lifecycle (discovery, persona mapping, wireframing, usability testing, and engineering handoff)
- Modern design systems ensuring pixel-perfect consistency across mobile and desktop interfaces

I would love to learn more about the design challenges your team is tackling at {company} and explore how my design system and prototyping skills can add immediate value.

You can explore my work and background here: {portfolio}

Best regards,

{candidate_name}
{phone} | {email}
"""

        # 3. Post-Application Follow-Up
        followup_subject = f"Following Up: Application for {title} - {candidate_name}"
        followup_body = f"""Hi {company} Hiring Team,

I hope you're having a productive week!

I am following up on my recent application submitted for the {title} opening at {company}. I remain very enthusiastic about the opportunity to join your team and help elevate your digital user experiences.

With 2+ years of experience designing scalable design systems and intuitive user interfaces in Figma, I am confident I can make an immediate, positive impact on {company}'s product suite. I am available with a {notice} notice period.

Please let me know if you need any additional portfolio walkthroughs or case study references from my side.

Thank you for your time and consideration!

Sincerely,

{candidate_name}
{phone} | {email}
{linkedin}
"""

        draft_bundle = {
            "job_id": job_id,
            "company_name": company,
            "job_title": title,
            "job_url": job_url,
            "candidate_name": candidate_name,
            "candidate_email": email,
            "drafts": {
                "recruiter_pitch": {
                    "type": "Recruiter Cold Email",
                    "subject": recruiter_subject,
                    "body": recruiter_body
                },
                "design_lead_pitch": {
                    "type": "Design Lead / Hiring Manager Pitch",
                    "subject": lead_subject,
                    "body": lead_body
                },
                "application_followup": {
                    "type": "Post-Application Follow-Up (Day 3-5)",
                    "subject": followup_subject,
                    "body": followup_body
                }
            }
        }

        # Save to disk as JSON and Markdown
        safe_company = "".join(c for c in company if c.isalnum() or c in ("-", "_")).lower()
        json_path = os.path.join(self.drafts_dir, f"{safe_company}_{job_id}_drafts.json")
        md_path = os.path.join(self.drafts_dir, f"{safe_company}_{job_id}_drafts.md")

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(draft_bundle, f, indent=2)

        md_content = f"""# Recruiter Outreach Drafts: {company} ({title})

> **Strict Human-in-the-Loop Rule:** Review, personalize if desired, and send from your own email account. The agent never sends emails directly.

---

### Option 1: Recruiter Direct Pitch
**Subject:** `{recruiter_subject}`

```text
{recruiter_body}
```

---

### Option 2: Design Lead / Hiring Manager Pitch
**Subject:** `{lead_subject}`

```text
{lead_body}
```

---

### Option 3: Post-Application Follow-Up
**Subject:** `{followup_subject}`

```text
{followup_body}
```
"""
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        logger.info(f"Generated outreach drafts for {company} at {md_path}")
        draft_bundle["saved_markdown_path"] = md_path
        draft_bundle["saved_json_path"] = json_path
        return draft_bundle

    def list_all_drafts(self) -> list:
        drafts = []
        if not os.path.exists(self.drafts_dir):
            return drafts
        for f in os.listdir(self.drafts_dir):
            if f.endswith("_drafts.json"):
                path = os.path.join(self.drafts_dir, f)
                try:
                    with open(path, "r", encoding="utf-8") as jf:
                        drafts.append(json.load(jf))
                except Exception as e:
                    logger.warning(f"Error reading draft {f}: {e}")
        return drafts
