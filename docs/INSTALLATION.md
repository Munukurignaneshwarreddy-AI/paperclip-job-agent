# 💻 Cross-PC / Laptop Installation Guide

This guide details how to clone, install, and run **Gnaneshwar AI** on any Windows, macOS, or Linux PC/laptop, specifically within the **Google Antigravity** environment or standard terminal.

---

## 🚀 1-Click Fast Track Installation

### Step 1: Clone the Repository
On your target PC or laptop, open your terminal (or Antigravity terminal) and run:

```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/<YOUR_REPOSITORY_NAME>.git
cd paperclip-job-agent
```

---

### Step 2: Run the Setup Script
Run the automated installation script:

```bash
chmod +x setup.sh
./setup.sh
```

**What the setup script does automatically:**
1. Checks for Python 3.9+
2. Creates and activates virtual environment (`.venv`)
3. Installs all required packages from `requirements.txt`
4. Downloads Playwright Chromium browser binaries
5. Validates the candidate profile (`data/profile.json`) and authentic resume (`data/M_Gnaneshwar_Reddy_Resume.pdf`)
6. Initializes the SQLite database (`data/jobs.db`)

---

## 👤 Replicating the Flow for Another Person on Another Laptop

To deploy this exact autonomous job application orchestration flow for **another candidate** on a new laptop where **Google Antigravity** is already installed:

### Step 1: Copy / Clone the Project to the New Laptop
* **Via GitHub:**
  ```bash
  git clone https://github.com/<YOUR_GITHUB_USERNAME>/paperclip-job-agent.git
  cd paperclip-job-agent
  ```
* **Or via AirDrop / USB / Google Drive:**
  Simply copy the entire `paperclip-job-agent` directory to the new laptop's Antigravity scratch workspace directory (e.g. `~/.gemini/antigravity/scratch/paperclip-job-agent`).

---

### Step 2: Run the 1-Click Setup Script
In the terminal on the new laptop:
```bash
chmod +x setup.sh
./setup.sh
```
This automatically sets up Python dependencies and downloads Playwright Chromium headless browsers.

---

### Step 3: Configure for the New Candidate in 60 Seconds
Run the built-in onboarding wizard:
```bash
python3 scripts/init_new_candidate.py
```
This interactive script will prompt for:
1. **Candidate Details:** Full Name, Email, Phone Number, City, State, Country
2. **Online Links:** LinkedIn URL, Portfolio / GitHub URL
3. **Job Preferences:** Target Job Titles (e.g., *Frontend Engineer*, *Data Analyst*, *Product Designer*), Years of Experience
4. **Compensation & Notice:** Current CTC, Expected CTC, Notice Period (e.g., *Immediate / 30 days*)
5. **Current Employer:** Enter their current company (automatically added to the permanent blacklist so the agent will never apply there!)
6. **Resume:** Provide the path to the candidate's authentic PDF resume (it copies it automatically to `data/resume.pdf` and locks it)
7. **Database Reset:** Type `yes` to archive old application history and start with a fresh database (`data/jobs.db`).

*(Alternatively, you can manually replace `data/resume.pdf` and edit `data/profile.json` and `data/job_preferences.json`).*

---

### Step 4: Open in Google Antigravity & Run the Flow
1. Open Google Antigravity on the new laptop.
2. Select **Open Folder** and choose the `paperclip-job-agent` directory.
3. In Antigravity chat, the new user can simply command the agent:
   * **Job Discovery:** *"Scan all 16 portals for jobs matching my profile in the last 24 hours"*
   * **Live Application:** *"Start applying to the top matched jobs in real time"*
   * **Recruiter Outreach:** *"Draft recruiter and design lead pitch emails for my target roles"*
4. **Live Human-in-the-Loop OTP:** When an ATS like Greenhouse sends an 8-character verification code to the new candidate's email, Antigravity displays the live screenshot and prompts them for the code in chat. Once they reply with the code, Antigravity injects it automatically and confirms submission!

---

## 🖥️ Running the Platform on Another PC

### 1. Launch the Live Obsidian SaaS Dashboard
```bash
python3 -m uvicorn src.dashboard.app:app --host 127.0.0.1 --port 8050
```
Open **`http://127.0.0.1:8050`** in your browser.  
Features available:
* **Approval Center:** Review candidate profiles, match scores, and application drafts.
* **16-Portal Discovery:** Trigger multi-portal crawls across Greenhouse, Lever, LinkedIn, Naukri, Indeed, Instahyre, etc.
* **Outreach Drafts:** View and copy generated recruiter pitches and follow-up emails.
* **Reports:** Export CSV summaries and view historical application analytics.

---

### 2. Run Daily First-Mover Job Hunt
To scan all 16 portals for newly posted jobs (< 24 hours), score them against your profile, and generate recruiter drafts:

```bash
python3 scripts/run_daily_hunter.py
```

---

### 3. Live Application with Human-in-the-Loop OTP
When submitting to portals with anti-bot email verification (such as Greenhouse):

```bash
python3 scripts/submit_live_with_code.py
```
* The script fills the candidate details, attaches `M_Gnaneshwar_Reddy_Resume.pdf`, and clicks submit.
* When Greenhouse sends an 8-character verification code to `munukurignaneshwarreddy@gmail.com`, the browser stays open live for up to 15 minutes.
* Simply enter the code into `data/otp_input.txt` (or via chat), and the script automatically inputs it and confirms submission.

---

## 🤖 Using with Google Antigravity on Another PC

When you open this folder inside Antigravity on another PC:

1. **Automatic Skill Recognition:** Antigravity reads [`skills/autonomous-job-application.md`](../skills/autonomous-job-application.md) and automatically loads the autonomous job agent workflow.
2. **Paperclip Agent Definition:** Antigravity recognizes the agent manifest in [`paperclip/agent_definition.json`](../paperclip/agent_definition.json).
3. **Daily Scheduled Automation:** You can tell Antigravity in chat:
   > *"Run the daily first-mover job hunt every morning at 9 AM"*  
   Antigravity will schedule and execute `scripts/run_daily_hunter.py` autonomously.

---

## 🔒 Security & Privacy Notice
* **Resume Unaltered:** The system is hardcoded to submit **only** the authentic byte-for-byte `data/M_Gnaneshwar_Reddy_Resume.pdf`.
* **Outreach Email Control:** The agent **never** accesses your personal email inbox or sends emails automatically. All emails are saved as drafts for your manual review and dispatch.
* **Blacklist Enforced:** Applications to blacklisted companies (e.g. `UXInterfacely IT Solutions LLP`) are permanently blocked by `WeightedScorer`.
