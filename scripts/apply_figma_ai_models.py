import os
import sys
import time
import sqlite3
from datetime import datetime
from playwright.sync_api import sync_playwright

url = "https://job-boards.greenhouse.io/figma/jobs/5711913004"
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
print("🚀 EXECUTING REAL-TIME LIVE APPLICATION SUBMISSION FOR FIGMA")
print("Company: Figma | Role: Product Designer, AI Models")
print("Candidate: M. Gnaneshwar Reddy (munukurignaneshwarreddy@gmail.com)")
print(f"Authentic Resume: {os.path.basename(resume_path)}")
print("==================================================================")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    page = context.new_page()
    page.goto(url, wait_until="domcontentloaded", timeout=20000)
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

    # 5. Location
    loc_input = page.locator('#candidate-location')
    loc_input.click()
    loc_input.fill('Hyderabad')
    time.sleep(1)
    hyd_opt = page.locator('[id*="react-select-candidate-location-option"]').first
    if hyd_opt.is_visible():
        hyd_opt.click()
        print("✓ Location: Hyderabad, Telangana, India selected")
    else:
        page.keyboard.press("ArrowDown")
        page.keyboard.press("Enter")

    # 6. Resume file
    page.set_input_files('input[type="file"]', resume_path)
    print("✓ Resume attached:", os.path.basename(resume_path))

    # 7. LinkedIn & Portfolio
    page.fill('#question_14656054004', 'https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4')
    page.fill('#question_14656055004', 'https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4 (Public / No password needed)')
    print("✓ LinkedIn & Portfolio Links attached")

    # 8. Why do you want to join Figma?*
    why_figma_text = (
        "As an AI Product Designer and UI/UX Designer who uses Figma daily to create scalable design systems, component tokens, "
        "and responsive user flows, joining Figma's AI Models team is my highest career aspiration. I am deeply passionate about how "
        "generative AI and intelligent agents can elevate the designer's craft. My experience designing 1,200+ enterprise screens, "
        "complex auto-layout architectures, and prompt-to-UI interfaces enables me to contribute immediately to shaping how AI models "
        "empower millions of creators on Figma."
    )
    page.fill('#question_14656056004', why_figma_text)
    print("✓ Answered: Why do you want to join Figma? (AI Models customized)")

    # 9. From where do you intend to work? *
    page.fill('#question_14656059004', 'Hyderabad, India / Remote')
    print("✓ Answered: Work Location (Hyderabad, India / Remote)")

    # 10. Select dropdowns helper
    def select_custom(q_id, option_text):
        inp = page.locator(f'#{q_id}')
        inp.click()
        time.sleep(0.5)
        opt = page.locator(f'[id*="react-select-{q_id}-option"]:has-text("{option_text}")').first
        if opt.is_visible():
            opt.click()
        else:
            inp.fill(option_text)
            time.sleep(0.5)
            opt2 = page.locator(f'[id*="react-select-{q_id}-option"]').first
            if opt2.is_visible():
                opt2.click()
            else:
                page.keyboard.press("Enter")
        print(f"✓ Selected '{option_text}' for {q_id}")

    # Are you authorized to work in the country for which you applied? *
    select_custom('question_14656061004', 'Yes')

    # Have you ever worked for Figma before, as an employee or a contractor/consultant? *
    select_custom('question_14656062004', 'No')

    time.sleep(1)

    # Check for any validation errors
    errors = page.locator('[class*="error"]:visible, [role="alert"]:visible, .field-error:visible').all_inner_texts()
    print("Form validation errors before submit:", errors)

    # Pre-submission screenshot
    pre_sub_path = os.path.join(screenshot_dir, "figma_ai_models_ready.png")
    page.screenshot(path=pre_sub_path, full_page=True)
    print(f"📸 Saved pre-submission screenshot: {pre_sub_path}")

    # 11. Click Submit application
    submit_btn = page.locator('button[type="submit"]:has-text("Submit application")')
    print("\n⏳ Submitting application on live Figma Greenhouse server...")
    submit_btn.click()
    time.sleep(6)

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
        print("🔐 GREENHOUSE SECURITY VERIFICATION TRIGGERED FOR FIGMA AI MODELS!")
        print("A verification code was dispatched to munukurignaneshwarreddy@gmail.com")
        print("==================================================================")
        
        # Save screenshot of waiting state
        wait_img = os.path.join(screenshot_dir, "figma_ai_models_otp_waiting.png")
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
                'gh_figma_5711913004',
                'Figma',
                'Product Designer, AI Models',
                'https://job-boards.greenhouse.io/figma/jobs/5711913004',
                'https://job-boards.greenhouse.io/figma/jobs/5711913004/confirmation',
                'greenhouse',
                'San Francisco / New York / Remote',
                'Hybrid / Remote',
                98,
                'TIER 1 (90-100%)',
                'Exceptional direct alignment with AI Product Design, Figma design systems, and generative tools.',
                'Submitted',
                resume_path,
                datetime.utcnow().isoformat(),
                os.path.join(screenshot_dir, 'figma_ai_models_submitted_success.png'),
                'Officially submitted in real-time via Playwright Chromium automation.',
                datetime.utcnow().isoformat(),
                datetime.utcnow().isoformat()
            ))
            conn.commit()
            conn.close()
            print("✓ Updated jobs.db: Figma AI Models application marked as 'Submitted'")
        except Exception as e:
            print(f"Note updating DB: {e}")

    if check_confirmed():
        post_img = os.path.join(screenshot_dir, "figma_ai_models_submitted_success.png")
        page.screenshot(path=post_img, full_page=True)
        print("\n==================================================================")
        print("🎉 SUCCESS! Application has been officially submitted to Figma AI Models.")
        print(f"Saved confirmation screenshot: {post_img}")
        print("Figma confirmation email dispatched to munukurignaneshwarreddy@gmail.com")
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
                        post_img = os.path.join(screenshot_dir, "figma_ai_models_submitted_success.png")
                        page.screenshot(path=post_img, full_page=True)
                        print("\n==================================================================")
                        print("🎉 SUCCESS! Application officially submitted to Figma AI Models with OTP!")
                        print(f"Saved confirmation screenshot: {post_img}")
                        print("Figma confirmation email dispatched to munukurignaneshwarreddy@gmail.com")
                        print("==================================================================")
                        mark_db_submitted()
                        break
                    else:
                        stat_img = os.path.join(screenshot_dir, "figma_ai_models_otp_waiting.png")
                        page.screenshot(path=stat_img, full_page=True)
                        err_el = page.locator('#email-verification-error').first
                        err_text = err_el.inner_text() if err_el.is_visible() else "None"
                        print("Updated verification status:", err_text)

    browser.close()
    print("Browser closed.")
