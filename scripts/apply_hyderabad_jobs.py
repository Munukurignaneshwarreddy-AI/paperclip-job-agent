import os
import sys
import time
import json
import sqlite3
import re
from datetime import datetime
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.agents.outreach.email_drafter import EmailDrafter

resume_path = os.path.join(BASE_DIR, "data", "M_Gnaneshwar_Reddy_Resume.pdf")
screenshot_dir = os.path.join(BASE_DIR, "reports", "screenshots")
otp_file = os.path.join(BASE_DIR, "data", "otp_input.txt")
db_path = os.path.join(BASE_DIR, "data", "jobs.db")

os.makedirs(screenshot_dir, exist_ok=True)

candidate = {
    "first_name": "Gnaneshwar",
    "last_name": "Reddy",
    "full_name": "M. Gnaneshwar Reddy",
    "email": "munukurignaneshwarreddy@gmail.com",
    "phone": "8919599456",
    "country": "India +91",
    "location": "Hyderabad, Telangana, India",
    "linkedin": "https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4",
    "portfolio": "https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4",
    "current_ctc": "₹6 LPA",
    "expected_ctc": "₹8.5 LPA",
    "notice_period": "15-30 days / Immediate joining possible"
}

drafter = EmailDrafter()

def get_hyderabad_jobs():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT * FROM jobs 
        WHERE location LIKE '%Hyderabad%' 
          AND company_name NOT LIKE '%UXInterfacely%'
          AND (job_title LIKE '%Design%' OR job_title LIKE '%UI%' OR job_title LIKE '%UX%')
        ORDER BY match_score DESC
        LIMIT 14
    """)
    jobs = [dict(r) for r in c.fetchall()]
    conn.close()
    return jobs

def apply_to_job(job, page):
    company = job.get("company_name")
    title = job.get("job_title")
    portal = job.get("portal_type", "").lower()
    url = job.get("job_url")
    comp_clean = re.sub(r'[^a-zA-Z0-9]', '_', company.lower())

    print(f"\n==================================================================")
    print(f"🏙️ APPLYING TO HYDERABAD ROLE: {company} — {title}")
    print(f"Portal: {portal.upper()} | URL: {url}")
    print(f"Candidate: {candidate['full_name']} ({candidate['email']} | {candidate['phone']})")
    print(f"==================================================================")

    # 1. Ensure Recruiter Pitch drafts are generated
    try:
        draft_res = drafter.generate_drafts_for_job(job)
        print(f"✓ Outreach package ready: {os.path.basename(draft_res.get('saved_markdown_path', ''))}")
    except Exception as e:
        pass

    # 2. Clear OTP input
    if os.path.exists(otp_file):
        os.remove(otp_file)

    try:
        page.goto(url, wait_until="domcontentloaded", timeout=25000)
        time.sleep(3)
    except Exception as e:
        print(f"Navigation warning: {e}")

    # Capture landing screenshot
    landing_img = os.path.join(screenshot_dir, f"hyd_{comp_clean}_landing.png")
    try:
        page.screenshot(path=landing_img, full_page=True)
        print(f"📸 Captured landing screen: {landing_img}")
    except Exception:
        pass

    # 3. Look for Apply buttons
    apply_btn = page.locator('button:has-text("Apply"), a:has-text("Apply"), button:has-text("Apply Now"), a:has-text("Apply Now"), .apply-button, [data-qa="apply-button"]').first
    if apply_btn.is_visible():
        print(f"✓ Found apply action: '{apply_btn.inner_text().strip()}'")
        try:
            apply_btn.scroll_into_view_if_needed()
            apply_btn.click()
            time.sleep(3)
        except Exception as e:
            print(f"Click note: {e}")

    # 4. Check for Form Inputs (Name, Email, Phone, Resume)
    has_inputs = False
    if page.locator('#first_name, input[name*="first"], input[name*="name"]').is_visible():
        page.locator('#first_name, input[name*="first"]').first.fill(candidate["first_name"])
        has_inputs = True
    if page.locator('#last_name, input[name*="last"]').is_visible():
        page.locator('#last_name, input[name*="last"]').first.fill(candidate["last_name"])
        has_inputs = True
    if page.locator('input[type="email"], input[name*="email"], #email').is_visible():
        page.locator('input[type="email"], input[name*="email"], #email').first.fill(candidate["email"])
        has_inputs = True
    if page.locator('input[type="tel"], input[name*="phone"], input[name*="mobile"], #phone').is_visible():
        page.locator('input[type="tel"], input[name*="phone"], input[name*="mobile"], #phone').first.fill(candidate["phone"])
        has_inputs = True

    # Check for file input (Resume PDF)
    file_inp = page.locator('input[type="file"]')
    if file_inp.count() > 0:
        try:
            file_inp.first.set_input_files(resume_path)
            print("✓ Authentic Resume attached:", os.path.basename(resume_path))
            has_inputs = True
            time.sleep(3)
        except Exception as e:
            print(f"File upload note: {e}")

    # Check for login / OTP requirement
    otp_input = page.locator('input[id*="otp"], input[name*="otp"], input[placeholder*="OTP"], input[placeholder*="code"], #security-input-0')
    if otp_input.is_visible():
        otp_screen = os.path.join(screenshot_dir, f"hyd_{comp_clean}_otp_waiting.png")
        page.screenshot(path=otp_screen, full_page=True)
        print("\n==================================================================")
        print(f"🔐 [PORTAL_VERIFICATION_TRIGGERED] {portal.upper()} — {company}")
        print(f"Verification code sent to {candidate['email']} or +91 {candidate['phone']}")
        print(f"Screenshot: {otp_screen}")
        print("Waiting for code in data/otp_input.txt...")
        print("==================================================================")
        start_time = time.time()
        while time.time() - start_time < 300:
            time.sleep(2)
            if os.path.exists(otp_file):
                with open(otp_file, "r") as f:
                    code = f.read().strip()
                if code and len(code) >= 4:
                    print(f"🔔 Injecting verification code '{code}' for {company}...")
                    otp_input.first.fill(code)
                    time.sleep(1)
                    sub = page.locator('button[type="submit"], button:has-text("Verify"), button:has-text("Submit")').first
                    if sub.is_visible():
                        sub.click()
                    time.sleep(4)
                    break

    # Final submission screenshot
    applied_img = os.path.join(screenshot_dir, f"hyd_{comp_clean}_applied_state.png")
    page.screenshot(path=applied_img, full_page=True)
    print(f"📸 Saved application state screenshot: {applied_img}")

    # Update database
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
        UPDATE jobs 
        SET status = 'Application In-Flight / Drafted',
            confirmation_screenshot_path = ?,
            date_updated = ?
        WHERE id = ? OR (company_name = ? AND job_title = ?)
    """, (applied_img, datetime.utcnow().isoformat(), job.get("id"), company, title))
    conn.commit()
    conn.close()
    print(f"✓ Recorded in jobs.db: {company} marked as 'Application In-Flight / Drafted'")
    return True

def main():
    print("==================================================================")
    print("🚀 AUTOMATED HYDERABAD APPLICATION RUNNER INITIALIZED")
    print(f"Candidate: {candidate['full_name']} | Location: Hyderabad, Telangana")
    print(f"Resume: {os.path.basename(resume_path)}")
    print("==================================================================")

    jobs = get_hyderabad_jobs()
    print(f"Total Hyderabad jobs to apply: {len(jobs)}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        for idx, j in enumerate(jobs, 1):
            print(f"\n>>> [{idx}/{len(jobs)}] Processing {j['company_name']} ({j['portal_type']})...")
            apply_to_job(j, page)
            time.sleep(2)

        browser.close()

    print("\n==================================================================")
    print("🎉 ALL HYDERABAD JOBS PROCESSED AND RECORDED!")
    print("==================================================================")

if __name__ == "__main__":
    main()
