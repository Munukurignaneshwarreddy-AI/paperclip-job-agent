import os
import sys
import unittest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.database.storage import JobStorage
from src.agents.matching.weighted_scorer import WeightedScorer
from src.agents.resume.resume_tailor import ResumeTailor
from src.agents.cover_letter.cover_letter_generator import CoverLetterGenerator
from src.automation.automation_service import AutomationService
from src.agents.mcp_server import GnaneshwarJobTools

class TestFullJobPipeline(unittest.TestCase):
    def setUp(self):
        self.storage = JobStorage()
        self.scorer = WeightedScorer()
        self.tailor = ResumeTailor()
        self.cover_gen = CoverLetterGenerator()
        self.tools = GnaneshwarJobTools()

    def test_01_profile_integrity(self):
        p = self.scorer.profile
        self.assertEqual(p["personal_details"]["full_legal_name"], "Gnaneshwar Munukuri Reddy")
        self.assertEqual(p["personal_details"]["display_name"], "M. Gnaneshwar Reddy")
        self.assertEqual(p["current_employment"]["company"], "UXInterfacely IT Solutions LLP")
        self.assertEqual(p["work_authorization"]["notice_period_days"], 15)
        self.assertIsNone(p["education"][0]["gpa"])

    def test_02_blacklist_enforcement(self):
        # Current employer must score 0 and be blocked
        res = self.scorer.score_job({
            "company_name": "UXInterfacely IT Solutions LLP",
            "job_title": "UI/UX Designer",
            "job_description": "Figma design system"
        })
        self.assertEqual(res["match_score"], 0)
        self.assertIn("Blacklisted", res["match_explanation"])

        # Excluded engineering/leadership title must score 0
        res2 = self.scorer.score_job({
            "company_name": "Google",
            "job_title": "Full Stack Software Engineer",
            "job_description": "React and Node"
        })
        self.assertEqual(res2["match_score"], 0)
        self.assertIn("Blacklisted", res2["match_explanation"])

    def test_03_design_scoring_calculation(self):
        # Realistic design role with Figma, Design Systems, Agile, Wireframing
        job = {
            "company_name": "Figma",
            "job_title": "Product Designer, AI Systems",
            "location": "Remote",
            "work_mode": "Remote",
            "job_description": "We need a Product Designer with experience in Figma, design systems, wireframing, prototyping, user research, agile methodologies, and AI workflows."
        }
        res = self.scorer.score_job(job)
        self.assertGreaterEqual(res["match_score"], 70)
        self.assertIn(res["match_tier"], ["Good Match", "Excellent Match"])
        self.assertIn("skills_match", res["match_breakdown"])

    def test_04_resume_and_cover_letter_customization(self):
        job = {
            "id": "test_figma_001",
            "company_name": "Figma",
            "job_title": "Product Designer",
            "job_description": "Experience with design systems, component libraries, accessibility, and AI tools."
        }
        resume_res = self.tailor.tailor_resume(job)
        self.assertTrue(os.path.exists(resume_res["pdf_path"]))
        self.assertGreater(os.path.getsize(resume_res["pdf_path"]), 500)

        cover_res = self.cover_gen.generate_cover_letter(job)
        self.assertTrue(os.path.exists(cover_res["file_path"]))
        self.assertIn("Figma", cover_res["cover_letter_text"])
        self.assertIn("1,200+ high-fidelity screens", cover_res["cover_letter_text"])

    def test_05_mandatory_approval_gate(self):
        # Must refuse submission without candidate confirmation
        refused = self.tools.approve_and_submit("non_existent_or_test", candidate_confirmed=False)
        self.assertFalse(refused["success"])
        self.assertEqual(refused["status"], "APPROVAL_REQUIRED")

if __name__ == "__main__":
    unittest.main()
