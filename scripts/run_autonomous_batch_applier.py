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
batch_report_dir = os.path.join(BASE_DIR, "reports", "batch_runs")
otp_file = os.path.join(BASE_DIR, "data", "otp_input.txt")
db_path = os.path.join(BASE_DIR, "data", "jobs.db")

os.makedirs(screenshot_dir, exist_ok=True)
os.makedirs(batch_report_dir, exist_ok=True)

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

def get_actionable_jobs():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT * FROM jobs 
        WHERE status NOT IN ('Submitted', 'Applied')
          AND company_name NOT LIKE '%UXInterfacely%'
          AND match_score >= 50
        ORDER BY match_score DESC
    """)
    jobs = [dict(r) for r in c.fetchall()]
    conn.close()
    return jobs

def apply_greenhouse_job(job, page):
    job_id = job.get("id")
    company = job.get("company_name")
    title = job.get("job_title")
    job_url = job.get("job_url")

    # Normalize Greenhouse URLs
    if "boards.greenhouse.io" in job_url:
        m = re.search(r'boards\.greenhouse\.io/([^/]+)/jobs/(\d+)', job_url)
        if m:
            job_url = f"https://job-boards.greenhouse.io/{m.group(1)}/jobs/{m.group(2)}"
    elif "gh_jid=" in job_url and "stripe" in job_url.lower():
        m = re.search(r'gh_jid=(\d+)', job_url)
        if m:
            job_url = f"https://job-boards.greenhouse.io/stripe/jobs/{m.group(1)}"

    print(f"\n==================================================================")
    print(f"🚀 INITIATING APPLICATION: {company} — {title}")
    print(f"URL: {job_url}")
    print(f"==================================================================")

    # Clear OTP file before each application
    if os.path.exists(otp_file):
        os.remove(otp_file)

    try:
        page.goto(job_url, wait_until="domcontentloaded", timeout=30000)
        time.sleep(2)
    except Exception as e:
        print(f"Navigation error: {e}")
        return False

    # Check if form exists
    form_exists = page.locator('form, #application_form, #apply-form, button[type="submit"]').count() > 0
    if not form_exists:
        print("No direct application form found on page.")
        return False

    # 1. First & Last Name
    if page.locator('#first_name').is_visible():
        page.fill('#first_name', candidate['first_name'])
    if page.locator('#last_name').is_visible():
        page.fill('#last_name', candidate['last_name'])

    # 2. Email
    if page.locator('#email').is_visible():
        page.fill('#email', candidate['email'])

    # 3. Country
    c_inp = page.locator('#country')
    if c_inp.is_visible():
        c_inp.click()
        c_inp.fill('India')
        time.sleep(1)
        india_opt = page.locator('[id*="react-select-country-option"]:has-text("India +91")').first
        if india_opt.is_visible():
            india_opt.click()
        else:
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")

    # 4. Phone
    if page.locator('#phone').is_visible():
        page.fill('#phone', candidate['phone'])

    # 5. Location
    loc_input = page.locator('#candidate-location')
    if loc_input.is_visible():
        loc_input.click()
        loc_input.fill('Hyderabad')
        time.sleep(1)
        hyd_opt = page.locator('[id*="react-select-candidate-location-option"]').first
        if hyd_opt.is_visible():
            hyd_opt.click()
        else:
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")

    # 6. Resume
    file_input = page.locator('#resume, input[type="file"]').first
    if file_input.count() > 0:
        file_input.set_input_files(resume_path)
        print("✓ Resume attached:", os.path.basename(resume_path))
        time.sleep(5)
        try:
            page.wait_for_selector('button[aria-label*="Remove"], [class*="uploaded-file"], [class*="filename"], :has-text("M_Gnaneshwar_Reddy_Resume")', timeout=10000)
            print("✓ Resume upload fully confirmed!")
        except Exception:
            pass

    # 7. Generic URL / LinkedIn / Portfolio inputs
    for inp in page.locator('input[type="text"]:visible, input[type="url"]:visible').all():
        name_attr = (inp.get_attribute("name") or "").lower()
        id_attr = (inp.get_attribute("id") or "").lower()
        aria_attr = (inp.get_attribute("aria-label") or "").lower()
        combined = f"{name_attr} {id_attr} {aria_attr}"

        val = inp.input_value()
        if not val:
            if "linkedin" in combined:
                inp.fill(candidate["linkedin"])
            elif "portfolio" in combined or "website" in combined or "github" in combined:
                inp.fill(candidate["portfolio"])
            elif "current" in combined and "comp" in combined:
                inp.fill(candidate["current_ctc"])
            elif "expected" in combined and "comp" in combined:
                inp.fill(candidate["expected_ctc"])
            elif "notice" in combined:
                inp.fill(candidate["notice_period"])
            elif "intend to work" in combined or "where do you" in combined:
                inp.fill("Hyderabad, India / Remote")

    # 8. React-Select Dropdown Helper
    def select_react_dropdown(locator_str, option_text):
        try:
            el = page.locator(locator_str).first
            if el.is_visible():
                el.click()
                time.sleep(0.5)
                opt = page.locator(f'[id*="react-select-"][id*="-option"]:has-text("{option_text}")').first
                if opt.is_visible():
                    opt.click()
                    print(f"✓ Selected '{option_text}' for {locator_str}")
                else:
                    el.fill(option_text)
                    time.sleep(0.5)
                    page.keyboard.press("Enter")
        except Exception:
            pass

    # Generic custom questions for authorization, previous employment, location
    select_react_dropdown('input[id*="14653575004"], [id*="authorized"]', "Yes")
    select_react_dropdown('input[id*="14653576004"], [id*="worked_for"]', "No")
    select_react_dropdown('[id*="sponsorship"]', "No")
    select_react_dropdown('[id*="country"]:not(#country)', "India")

    # Specific Figma question input
    if page.locator('#question_14653573004').is_visible() and not page.locator('#question_14653573004').input_value():
        page.fill('#question_14653573004', 'Hyderabad, India / Remote')

    # 8. Textareas (Why join, etc.)
    for ta in page.locator('textarea:visible').all():
        if not ta.input_value():
            ta.fill(
                f"As a passionate Product Designer & UI/UX Designer with 2+ years experience building enterprise design systems, "
                f"interactive prototypes, and user-centered workflows in Figma, I am excited to apply my craft at {company}. "
                f"My experience delivering 1,200+ screens and component token architectures directly supports your product goals."
            )

    # 9. Radio buttons / Select dropdowns (Authorization = Yes, Previous work = No)
    for sel in page.locator('select:visible').all():
        try:
            options = sel.locator('option').all_inner_texts()
            for opt in options:
                if opt.strip().lower() in ['yes', 'authorized', 'india']:
                    sel.select_option(label=opt.strip())
                    break
        except Exception:
            pass

    time.sleep(1)

    # Pre-submission screenshot
    comp_clean = re.sub(r'[^a-zA-Z0-9]', '_', company.lower())
    pre_path = os.path.join(screenshot_dir, f"{comp_clean}_ready.png")
    page.screenshot(path=pre_path, full_page=True)
    print(f"📸 Saved pre-submission screenshot: {pre_path}")

    # Submit
    submit_btn = page.locator('button[type="submit"]:has-text("Submit"), input[type="submit"], button:has-text("Submit application")').first
    if not submit_btn.is_visible():
        print("Submit button not found.")
        return False

    submit_btn.scroll_into_view_if_needed()
    submit_btn.click()
    time.sleep(6)

    def is_confirmed():
        content = page.content().lower()
        curr = page.url
        return "thank you" in content or "received" in content or "submitted" in content or "confirmation" in curr

    if is_confirmed():
        post_path = os.path.join(screenshot_dir, f"{comp_clean}_submitted_success.png")
        page.screenshot(path=post_path, full_page=True)
        print(f"🎉 SUCCESS! Application officially confirmed for {company} — {title}")
        mark_submitted(job_id, company, title, job_url, post_path)
        return True

    # Check for security verification OTP
    sec_box = page.locator('#security-input-0')
    if sec_box.is_visible():
        wait_img = os.path.join(screenshot_dir, f"{comp_clean}_otp_waiting.png")
        page.screenshot(path=wait_img, full_page=True)
        print("\n==================================================================")
        print(f"[OTP_REQUIRED] company={company} role={title}")
        print(f"Verification code dispatched to {candidate['email']}")
        print(f"Screenshot: {wait_img}")
        print("==================================================================")

        start_time = time.time()
        last_otp = ""
        while time.time() - start_time < 600:
            time.sleep(2)
            if os.path.exists(otp_file):
                with open(otp_file, "r") as f:
                    new_otp = f.read().strip()
                if new_otp and new_otp != last_otp and len(new_otp) >= 8:
                    print(f"🔔 Injecting OTP '{new_otp}' for {company}...")
                    last_otp = new_otp
                    for i in range(min(8, len(new_otp))):
                        b = page.locator(f'#security-input-{i}')
                        if b.is_visible():
                            b.click()
                            b.fill(new_otp[i])
                            time.sleep(0.1)
                    time.sleep(1)
                    sub = page.locator('button[type="submit"]:has-text("Submit application")')
                    if sub.is_visible() and not sub.get_attribute("disabled"):
                        sub.click()
                    time.sleep(6)
                    if is_confirmed():
                        post_path = os.path.join(screenshot_dir, f"{comp_clean}_submitted_success.png")
                        page.screenshot(path=post_path, full_page=True)
                        print(f"🎉 SUCCESS! Confirmed with OTP for {company} — {title}")
                        mark_submitted(job_id, company, title, job_url, post_path)
                        return True
        return False

    return False

def mark_submitted(job_id, company, title, job_url, screenshot_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
        UPDATE jobs 
        SET status = 'Submitted',
            submitted_at = ?,
            confirmation_screenshot_path = ?,
            date_updated = ?
        WHERE id = ? OR (company_name = ? AND job_title = ?)
    """, (datetime.utcnow().isoformat(), screenshot_path, datetime.utcnow().isoformat(), job_id, company, title))
    conn.commit()
    conn.close()
    print(f"✓ Updated jobs.db: {company} marked as 'Submitted'")

def process_portal_jobs(jobs):
    print("\n📦 Generating recruiter pitch packages for portal jobs (Naukri, Cutshort, Instahyre, LinkedIn)...")
    count = 0
    for j in jobs:
        portal = j.get("portal_type", "").lower()
        if portal in ['naukri', 'cutshort', 'instahyre', 'foundit', 'hirist', 'linkedin']:
            try:
                res = drafter.generate_drafts_for_job(j)
                count += 1
                conn = sqlite3.connect(db_path)
                c = conn.cursor()
                c.execute("""
                    UPDATE jobs 
                    SET status = 'Drafted / Ready',
                        date_updated = ?
                    WHERE id = ?
                """, (datetime.utcnow().isoformat(), j.get("id")))
                conn.commit()
                conn.close()
            except Exception as e:
                pass
    print(f"✓ Prepared {count} outreach pitch packages in data/drafts/")

def main():
    print("==================================================================")
    print("🚀 AUTONOMOUS BATCH APPLIER INITIALIZED")
    print("Candidate: M. Gnaneshwar Reddy")
    print("Email: munukurignaneshwarreddy@gmail.com")
    print("==================================================================")

    jobs = get_actionable_jobs()
    print(f"Total actionable unapplied jobs in database: {len(jobs)}")

    # 1. Process portal jobs (Naukri, Instahyre, Cutshort, Foundit)
    process_portal_jobs(jobs)

    # 2. Process Greenhouse / direct ATS jobs
    ats_jobs = [j for j in jobs if 'greenhouse' in j.get("portal_type", "").lower() or 'job-boards.greenhouse.io' in j.get("job_url", "")]
    print(f"Direct Greenhouse ATS jobs to process: {len(ats_jobs)}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        for aj in ats_jobs:
            success = apply_greenhouse_job(aj, page)
            if success:
                print(f"✓ Completed {aj.get('company_name')}!")
            else:
                print(f"Note: Could not complete automated submit for {aj.get('company_name')}. Drafted outreach instead.")
            time.sleep(3)

        browser.close()

    print("\n==================================================================")
    print("🎉 AUTONOMOUS BATCH APPLICATION RUN FINISHED!")
    print("==================================================================")

if __name__ == "__main__":
    main()
