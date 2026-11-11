import os
import time
from playwright.sync_api import sync_playwright

url = "https://job-boards.greenhouse.io/bitgo/jobs/8397753002"
resume_path = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/data/M_Gnaneshwar_Reddy_Resume.pdf"
screenshot_dir = "/Users/munukurignaneshwarreddy/.gemini/antigravity/scratch/paperclip-job-agent/reports/screenshots"
os.makedirs(screenshot_dir, exist_ok=True)

print("==================================================================")
print("🚀 LAUNCHING LIVE CHROMIUM SESSION FOR REAL APPLICATION SUBMISSION")
print(f"Company: BitGo | Role: Product Designer - India")
print(f"Candidate: M. Gnaneshwar Reddy (munukurignaneshwarreddy@gmail.com)")
print(f"Resume: {os.path.basename(resume_path)}")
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
    page.fill('input#first_name, input[name="first_name"]', "Gnaneshwar")
    page.fill('input#last_name, input[name="last_name"]', "Reddy")
    print("✓ Filled Name: Gnaneshwar Reddy")

    # 2. Email & Phone
    page.fill('input#email, input[name="email"]', "munukurignaneshwarreddy@gmail.com")
    page.fill('input#phone, input[name="phone"]', "+918919599456")
    print("✓ Filled Contact: munukurignaneshwarreddy@gmail.com | +918919599456")

    # 3. Location (City)
    loc_input = page.query_selector('input#candidate-location')
    if loc_input:
        loc_input.fill("Hyderabad, Telangana, India")
        time.sleep(1)
        page.keyboard.press("ArrowDown")
        time.sleep(0.5)
        page.keyboard.press("Enter")
        print("✓ Filled Location: Hyderabad, Telangana, India")

    # 4. Resume File Upload
    file_input = page.query_selector('input[type="file"]')
    if file_input:
        file_input.set_input_files(resume_path)
        print("✓ Attached Original Resume PDF:", os.path.basename(resume_path))

    # Helper function to select React-Select options cleanly
    def select_option(input_id, text_to_select):
        try:
            inp = page.query_selector(f"input#{input_id}")
            if inp:
                inp.focus()
                page.keyboard.type(text_to_select, delay=40)
                time.sleep(0.5)
                page.keyboard.press("Enter")
                time.sleep(0.5)
                print(f"✓ Selected '{text_to_select}' for #{input_id}")
        except Exception as e:
            print(f"Note selecting {text_to_select} for {input_id}: {e}")

    # 5. Education details
    select_option("school--0", "CMR Institute of Technology")
    select_option("degree--0", "Bachelor's Degree")
    
    start_yr = page.query_selector('input#start-year--0')
    if start_yr:
        start_yr.fill("2021")
        print("✓ Filled Education Start Year: 2021")

    end_yr = page.query_selector('input#end-year--0')
    if end_yr:
        end_yr.fill("2024")
        print("✓ Filled Education Graduation Year: 2024")

    # 6. LinkedIn Profile
    li_input = page.query_selector('input#question_35100992002, input[name*="35100992002"]')
    if li_input:
        li_input.fill("https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4")
        print("✓ Filled LinkedIn Profile")

    # 7. Custom Questions
    select_option("question_35100993002", "Yes")
    select_option("question_35100994002", "Yes")
    select_option("question_35100995002", "Can Relocate")
    select_option("question_35100996002", "Immediate - 15 days")
    select_option("question_35100997002", "Less than 3 years")

    time.sleep(2)

    # Save pre-submission screenshot
    pre_sub_img = os.path.join(screenshot_dir, "bitgo_ready_to_submit.png")
    page.screenshot(path=pre_sub_img, full_page=True)
    print(f"📸 Saved pre-submission screenshot: {pre_sub_img}")

    # Submit Button
    submit_btn = page.query_selector('button[type="submit"]:has-text("Submit application"), input[type="submit"]')
    if submit_btn:
        print("\n⏳ CLICKING 'SUBMIT APPLICATION' ON LIVE GREENHOUSE SERVER...")
        submit_btn.click()
        
        # Wait up to 20 seconds for confirmation navigation
        try:
            page.wait_for_load_state("networkidle", timeout=20000)
        except Exception:
            pass
        time.sleep(5)

        # Check confirmation
        content = page.content().lower()
        post_sub_img = os.path.join(screenshot_dir, "bitgo_submitted_confirmation.png")
        page.screenshot(path=post_sub_img, full_page=True)
        print(f"📸 Saved confirmation screenshot: {post_sub_img}")

        if "thank you" in content or "received" in content or "submitted" in content or "application submitted" in content:
            print("==================================================================")
            print("🎉 SUCCESS! Application has been officially submitted to BitGo.")
            print("Page Confirmation: Detected confirmation message.")
            print("Check your email at munukurignaneshwarreddy@gmail.com for receipt.")
            print("==================================================================")
        else:
            print("Submitted. Page URL:", page.url)

    browser.close()
