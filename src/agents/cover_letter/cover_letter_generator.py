import os
import json
from typing import Dict, Any

class CoverLetterGenerator:
    def __init__(self, profile_path: str = None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(base_dir, "..", "..", ".."))
        if profile_path is None:
            profile_path = os.path.join(project_root, "data", "profile.json")

        with open(profile_path, "r", encoding="utf-8") as f:
            self.profile = json.load(f)

        self.output_dir = os.path.join(project_root, "output", "cover_letters")
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_cover_letter(self, job: Dict[str, Any]) -> Dict[str, Any]:
        job_id = job.get("id", "temp_job")
        company = job.get("company_name", "the Hiring Team")
        title = job.get("job_title", "UI/UX Designer")

        p = self.profile
        name = p["personal_details"]["display_name"]
        email = p["personal_details"]["email"]
        phone = p["personal_details"]["phone"]
        portfolio = p["online_presence"]["portfolio"]
        linkedin = p["online_presence"]["linkedin"]

        letter_text = f"""Dear Hiring Team at {company},

I am writing to express my enthusiastic interest in the {title} role at {company}. With 2+ years of hands-on experience designing user-centric interfaces across Web, iOS, Android, and enterprise SaaS ecosystems, I specialize in transforming complex workflows into clean, accessible, and intuitive digital products.

In my recent work on an enterprise banking and payment management platform (Elavon Pay), I designed and delivered over 1,200+ high-fidelity screens, maintained scalable Light and Dark Mode design systems, and collaborated closely with cross-functional teams in Agile/Lean UX environments. Furthermore, I integrate modern AI tools (Figma AI, ChatGPT, Claude, Midjourney) and prompt engineering to accelerate research synthesis, edge-case discovery, and wireframe ideation while maintaining the highest standard of visual consistency and WCAG accessibility.

I am based in Hyderabad, India with a 15-day notice period, and I am eager to bring my user-centered design approach and technical handoff discipline to the design team at {company}.

Thank you for your time and consideration. You can view my portfolio at {portfolio} and connect with me on LinkedIn at {linkedin}.

Sincerely,
{name}
{phone} | {email}
"""

        txt_path = os.path.join(self.output_dir, f"{job_id}_cover_letter.txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(letter_text)

        return {
            "cover_letter_text": letter_text,
            "file_path": txt_path
        }
