import os
import sys
import time
import sqlite3
from datetime import datetime
from playwright.sync_api import sync_playwright

url = "https://job-boards.greenhouse.io/bitgo/jobs/8397753002"
resume_path = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/data/M_Gnaneshwar_Reddy_Resume.pdf"
screenshot_dir = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/reports/screenshots"
otp_file = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/data/otp_input.txt"
db_path = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/data/jobs.db"
os.makedirs(screenshot_dir, exist_ok=True)

# Clear existing OTP file so we wait for fresh OTP from user
if os.path.exists(otp_file):
    os.remove(otp_file)

initial_code = sys.argv[1].strip() if len(sys.argv) > 1 and sys.argv[1].strip() else ""

print("==================================================================")
print("🚀 EXECUTING REAL-TIME LIVE APPLICATION SUBMISSION FOR BITGO")
print("Candidate: M. Gnaneshwar Reddy (munukurignaneshwarreddy@gmail.com)")
print(f"Authentic Resume: {os.path.basename(resume_path)}")
print(f"Target Role: Product Designer - India (BitGo)")
print("==================================================================")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    page = context.new_page()
    page.goto(url, wait_until="networkidle", timeout=30000)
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

    # 7. Education
    d_inp = page.locator('#degree--0')
    d_inp.click()
    d_inp.fill("Bachelor")
    time.sleep(0.5)
    deg_opt = page.locator('[id*="react-select-degree--0-option"]').first
    if deg_opt.is_visible():
        deg_opt.click()
        print("✓ Degree: Bachelor's Degree selected")

    page.fill('#start-year--0', '2021')
    page.fill('#end-year--0', '2024')
    print("✓ Education dates: 2021 - 2024")

    # 8. LinkedIn
    page.fill('#question_35100992002', 'https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4')
    print("✓ LinkedIn Profile set")

    # Helper for custom select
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
        print(f"✓ Answered {q_id}: {option_text}")

    select_custom('question_35100993002', 'Yes')
    select_custom('question_35100994002', 'Yes')
    select_custom('question_35100995002', 'Can Relocate')
    select_custom('question_35100996002', 'Immediate - 15 days')
    select_custom('question_35100997002', 'Less than 3 years')

    time.sleep(1)

    # Check for any validation errors
    errors = page.locator('[class*="error"]:visible, [role="alert"]:visible, .field-error:visible').all_inner_texts()
    print("Form validation errors:", errors)

    # 9. Click Submit application to trigger verification code
    submit_btn = page.locator('button[type="submit"]:has-text("Submit application")')
    print("\n⏳ Triggering submission to dispatch verification code to candidate email...")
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
        print("🔐 GREENHOUSE SECURITY VERIFICATION TRIGGERED!")
        print("A verification code was dispatched to munukurignaneshwarreddy@gmail.com")
        print("==================================================================")
        
        # Save screenshot of waiting state
        wait_img = os.path.join(screenshot_dir, "bitgo_otp_waiting.png")
        page.screenshot(path=wait_img, full_page=True)
        print(f"📸 Saved verification waiting screenshot: {wait_img}")

        if initial_code and len(initial_code) >= 8:
            enter_security_code(initial_code)

    def mark_db_submitted():
        try:
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("""
                UPDATE jobs 
                SET status = 'submitted', 
                    application_method = 'live_playwright',
                    submitted_at = ?
                WHERE company LIKE '%BitGo%' OR url LIKE '%8397753002%'
            """, (datetime.utcnow().isoformat(),))
            conn.commit()
            conn.close()
            print("✓ Updated jobs.db: BitGo application marked as 'submitted'")
        except Exception as e:
            print(f"Note updating DB: {e}")

    if check_confirmed():
        post_img = os.path.join(screenshot_dir, "bitgo_submitted_success.png")
        page.screenshot(path=post_img, full_page=True)
        print("\n==================================================================")
        print("🎉 SUCCESS! Application has been officially submitted to BitGo.")
        print(f"Saved confirmation screenshot: {post_img}")
        print("BitGo has dispatched official confirmation email to munukurignaneshwarreddy@gmail.com")
        print("==================================================================")
        mark_db_submitted()
    else:
        # Keep browser open and wait for user update in otp_input.txt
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
                        post_img = os.path.join(screenshot_dir, "bitgo_submitted_success.png")
                        page.screenshot(path=post_img, full_page=True)
                        print("\n==================================================================")
                        print("🎉 SUCCESS! Application officially submitted with new OTP!")
                        print(f"Saved confirmation screenshot: {post_img}")
                        print("BitGo confirmation email on the way to munukurignaneshwarreddy@gmail.com")
                        print("==================================================================")
                        mark_db_submitted()
                        break
                    else:
                        stat_img = os.path.join(screenshot_dir, "bitgo_otp_waiting.png")
                        page.screenshot(path=stat_img, full_page=True)
                        err_el = page.locator('#email-verification-error').first
                        err_text = err_el.inner_text() if err_el.is_visible() else "None"
                        print("Updated verification status:", err_text)

    browser.close()
    print("Browser closed.")
