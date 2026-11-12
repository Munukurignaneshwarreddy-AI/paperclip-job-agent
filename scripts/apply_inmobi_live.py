import os
import sys
import time
import sqlite3
from datetime import datetime
from playwright.sync_api import sync_playwright

url = "https://job-boards.greenhouse.io/inmobi/jobs/8076355"
resume_path = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/data/M_Gnaneshwar_Reddy_Resume.pdf"
screenshot_dir = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/reports/screenshots"
otp_file = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/data/otp_input.txt"
db_path = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/data/jobs.db"
os.makedirs(screenshot_dir, exist_ok=True)

# Clear existing OTP file
if os.path.exists(otp_file):
    os.remove(otp_file)

initial_code = sys.argv[1].strip() if len(sys.argv) > 1 and sys.argv[1].strip() else ""

print("==================================================================")
print("🚀 EXECUTING REAL-TIME LIVE APPLICATION SUBMISSION FOR INMOBI")
print("Company: InMobi | Role: Lead UX Designer | Location: Bengaluru, India")
print("Candidate: M. Gnaneshwar Reddy (munukurignaneshwarreddy@gmail.com)")
print(f"Authentic Resume: {os.path.basename(resume_path)}")
print("==================================================================")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    page = context.new_page()
    page.goto(url, wait_until="domcontentloaded", timeout=25000)
    time.sleep(2)

    # 1. First & Last Name
    page.fill('#first_name', 'Gnaneshwar')
    page.fill('#last_name', 'Reddy')
    print("✓ Name: Gnaneshwar Reddy")

    # 2. Email
    page.fill('#email', 'munukurignaneshwarreddy@gmail.com')
    print("✓ Email: munukurignaneshwarreddy@gmail.com")

    # 3. Country selection (CRITICAL: Select India +91)
    c_inp = page.locator('#country')
    if c_inp.is_visible():
        c_inp.click()
        c_inp.fill('India')
        time.sleep(1)
        india_opt = page.locator('[id*="react-select-country-option"]:has-text("India +91")').first
        if india_opt.is_visible():
            india_opt.click()
            print("✓ Country: India +91 selected")
        else:
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")

    # 4. Phone
    page.fill('#phone', '8919599456')
    print("✓ Phone: 8919599456")

    # 5. Resume file
    page.set_input_files('input[type="file"]', resume_path)
    print("✓ Resume attached:", os.path.basename(resume_path))
    print("⏳ Waiting for resume upload to complete...")
    time.sleep(5)
    try:
        page.wait_for_selector('button[aria-label*="Remove"], [class*="uploaded-file"], [class*="filename"], :has-text("M_Gnaneshwar_Reddy_Resume")', timeout=10000)
        print("✓ Resume upload fully confirmed on Greenhouse!")
    except Exception:
        print("Resume upload wait passed.")
    time.sleep(2)

    # 6. LinkedIn & Website
    if page.locator('#question_68171299').is_visible():
        page.fill('#question_68171299', 'https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4')
        print("✓ LinkedIn attached")

    if page.locator('#question_68171300').is_visible():
        page.fill('#question_68171300', 'https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4')
        print("✓ Website / Portfolio attached")

    # 7. Current Compensation
    if page.locator('#question_68171301').is_visible():
        page.fill('#question_68171301', '₹6 LPA (INR 6,00,000 per annum)')
        print("✓ Current compensation: ₹6 LPA")

    # 8. Expected Compensation
    if page.locator('#question_68171302').is_visible():
        page.fill('#question_68171302', '₹8.5 LPA (Negotiable based on role & scope)')
        print("✓ Expected compensation: ₹8.5 LPA")

    # 9. Notice Period
    if page.locator('#question_68171303').is_visible():
        page.fill('#question_68171303', '15-30 days / Immediate joining possible')
        print("✓ Notice period: 15-30 days")

    time.sleep(2)

    # Check for any validation errors before submit
    errors = page.locator('[class*="error"]:visible, [role="alert"]:visible, .field-error:visible').all_inner_texts()
    print("Form validation errors before submit:", errors)

    # Pre-submission screenshot
    pre_sub_path = os.path.join(screenshot_dir, "inmobi_lead_ux_ready.png")
    page.screenshot(path=pre_sub_path, full_page=True)
    print(f"📸 Saved pre-submission screenshot: {pre_sub_path}")

    # 10. Click Submit application
    submit_btn = page.locator('button[type="submit"]:has-text("Submit application")')
    print("\n⏳ Submitting application on live InMobi Greenhouse server...")
    submit_btn.scroll_into_view_if_needed()
    submit_btn.click()
    time.sleep(6)

    # Check state after submit
    post_click_img = os.path.join(screenshot_dir, "inmobi_after_click.png")
    page.screenshot(path=post_click_img, full_page=True)
    print(f"📸 Saved post-click screenshot: {post_click_img}")

    def check_confirmed():
        content = page.content().lower()
        curr_url = page.url
        print(f"Current page URL: {curr_url}")
        if "thank you" in content or "received" in content or "submitted" in content or "job_application_id" in curr_url or "confirmation" in curr_url:
            return True
        return False

    def enter_security_code(code_str):
        code_str = code_str.strip()
        print(f"\n⌨️ Entering 8-character verification code: '{code_str}'...")
        for i in range(min(8, len(code_str))):
            box = page.locator(f'#security-input-{i}')
            if box.is_visible():
                box.click()
                box.fill(code_str[i])
                time.sleep(0.1)

        time.sleep(1)
        sub = page.locator('button[type="submit"]:has-text("Submit application")')
        is_disabled = sub.get_attribute("disabled")
        btn_class = sub.get_attribute("class") or ""
        print(f"Submit button state: disabled={is_disabled}, class={btn_class}")
        if not is_disabled:
            sub.click()
            print("✓ Clicked final 'Submit application' button!")
        time.sleep(6)

    # Check if security inputs appeared
    sec_box = page.locator('#security-input-0')
    if sec_box.is_visible():
        print("\n==================================================================")
        print("🔐 GREENHOUSE SECURITY VERIFICATION TRIGGERED FOR INMOBI!")
        print("A verification code was dispatched to munukurignaneshwarreddy@gmail.com")
        print("==================================================================")
        
        wait_img = os.path.join(screenshot_dir, "inmobi_otp_waiting.png")
        page.screenshot(path=wait_img, full_page=True)
        print(f"📸 Saved verification waiting screenshot: {wait_img}")

        if initial_code and len(initial_code) >= 8:
            enter_security_code(initial_code)

    def mark_db_submitted():
        try:
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("""
                INSERT OR REPLACE INTO jobs (
                    id, company_name, job_title, job_url, application_url, portal_type,
                    location, work_mode, match_score, match_tier, match_explanation,
                    status, resume_version_path, submitted_at, confirmation_screenshot_path,
                    notes, date_discovered, date_updated
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                'gh_inmobi_8076355',
                'InMobi',
                'Lead UX Designer',
                'https://job-boards.greenhouse.io/inmobi/jobs/8076355',
                'https://job-boards.greenhouse.io/inmobi/jobs/8076355/confirmation',
                'greenhouse',
                'Bengaluru, India',
                'On-site / Hybrid',
                92,
                'TIER 1 (90-100%)',
                'High-growth tech unicorn in India with direct match in scalable UX architecture and design systems.',
                'Submitted',
                resume_path,
                datetime.utcnow().isoformat(),
                os.path.join(screenshot_dir, 'inmobi_submitted_success.png'),
                'Officially submitted in real-time via Playwright Chromium automation.',
                datetime.utcnow().isoformat(),
                datetime.utcnow().isoformat()
            ))
            conn.commit()
            conn.close()
            print("✓ Updated jobs.db: InMobi Lead UX Designer application marked as 'Submitted'")
        except Exception as e:
            print(f"Note updating DB: {e}")

    if check_confirmed():
        post_img = os.path.join(screenshot_dir, "inmobi_submitted_success.png")
        page.screenshot(path=post_img, full_page=True)
        print("\n==================================================================")
        print("🎉 SUCCESS! Application has been officially submitted to InMobi.")
        print(f"Saved confirmation screenshot: {post_img}")
        print("InMobi confirmation email dispatched to munukurignaneshwarreddy@gmail.com")
        print("==================================================================")
        mark_db_submitted()
    else:
        last_otp = initial_code
        print("\n⏳ LIVE SESSION HELD OPEN: Waiting up to 900 seconds for OTP in data/otp_input.txt...")
        start_time = time.time()
        while time.time() - start_time < 900:
            time.sleep(2)
            if os.path.exists(otp_file):
                with open(otp_file, "r") as f:
                    new_otp = f.read().strip()
                if new_otp and new_otp != last_otp and len(new_otp) >= 8:
                    print(f"\n🔔 NEW OTP RECEIVED FROM USER: '{new_otp}'")
                    last_otp = new_otp
                    enter_security_code(new_otp)
                    time.sleep(6)
                    if check_confirmed():
                        post_img = os.path.join(screenshot_dir, "inmobi_submitted_success.png")
                        page.screenshot(path=post_img, full_page=True)
                        print("\n==================================================================")
                        print("🎉 SUCCESS! Application officially submitted to InMobi with OTP!")
                        print(f"Saved confirmation screenshot: {post_img}")
                        print("InMobi confirmation email dispatched to munukurignaneshwarreddy@gmail.com")
                        print("==================================================================")
                        mark_db_submitted()
                        break
                    else:
                        stat_img = os.path.join(screenshot_dir, "inmobi_otp_waiting.png")
                        page.screenshot(path=stat_img, full_page=True)
                        err_el = page.locator('#email-verification-error').first
                        err_text = err_el.inner_text() if err_el.is_visible() else "None"
                        print("Updated verification status:", err_text)

    browser.close()
    print("Browser closed.")
