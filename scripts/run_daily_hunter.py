#!/usr/bin/env python3
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.agents.daily_hunter import DailyJobHunter

def main():
    print("==================================================================")
    print("🚀 GNANESHWAR AI — DAILY FIRST-MOVER JOB HUNTER")
    print("Candidate: M. Gnaneshwar Reddy (munukurignaneshwarreddy@gmail.com)")
    print("Scanning 16 Global & Indian Tech Job Portals...")
    print("==================================================================")

    hunter = DailyJobHunter()
    report = hunter.execute_daily_run()

    print("\n------------------------------------------------------------------")
    print(f"✓ Portals Scanned: {report['portals_scanned']}")
    print(f"✓ Fresh Jobs Discovered: {report['total_new_indexed']}")
    print(f"✓ Tier 1 Matches (>= 85%): {report['tier1_high_matches']}")
    print(f"✓ Recruiter Drafts Generated: {report['drafts_prepared']}")
    print(f"✓ Report Saved: {report.get('markdown_report_path')}")
    print("------------------------------------------------------------------")
    print("Top Actionable Openings:")
    for j in report.get("top_actionable_jobs", [])[:5]:
        print(f"  * {j['company']} - {j['title']} ({j['score']}%) [{j['portal']}]")
    print("==================================================================")

if __name__ == "__main__":
    main()
