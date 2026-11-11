# Skill: Autonomous UI/UX Job Discovery, Matching & Application

**Skill Identifier:** `autonomous-job-application`  
**Target Candidate:** M. Gnaneshwar Reddy  
**Specialization:** UI/UX Designer & Product Designer (2+ Years Experience, Hyderabad, India)  
**Safety Classification:** Level 4 (Autonomous 16-Portal Discovery, Matching, Email Drafting & Playwright Form Filling; Human-in-the-Loop Verification for Submissions)

---

## 1. Operating Principles & Strict Guardrails

1. **Email Outreach — Draft Only:**
   - The agent MUST NEVER send emails directly from the candidate's account or request raw inbox access.
   - All recruiter outreach, hiring manager cold pitches, and post-application follow-ups MUST be drafted to `data/drafts/` for Gnaneshwar to review and manually dispatch.
2. **Authentication — Human-in-the-Loop OTP:**
   - When career portals enforce anti-bot email verification or 2FA, the browser session is held open live for up to 15 minutes.
   - The agent prompts Gnaneshwar with the screen state and alert.
   - Gnaneshwar supplies the OTP code via chat or `data/otp_input.txt`, and the agent enters it live to complete submission.
3. **Resume Integrity Lock:**
   - Applications MUST strictly submit Gnaneshwar's authentic uploaded resume PDF (`data/M_Gnaneshwar_Reddy_Resume.pdf`).
   - The agent MUST NEVER alter, rewrite, or fabricate candidate qualifications or employment history.
4. **Current Employer Blacklist:**
   - Hard blacklist: `UXInterfacely IT Solutions LLP` and variants (`UXINTERFACELY`, `UXInterfacely`). Never index or apply.
5. **Daily First-Mover Execution:**
   - The agent runs daily scans to identify jobs posted within the last 24 hours across 16 supported portals, ensuring first-mover advantage.

---

## 2. 16 Supported Job Portals

1. **Greenhouse** (Direct ATS for 30+ top tech companies: Figma, Canva, Stripe, Miro, Datadog, Reddit, BitGo)
2. **Lever** (Direct ATS for 15+ companies: Atlassian, Postman, Spotify, Buffer, InMobi)
3. **LinkedIn Jobs** (Live guest search for UI/UX and Product Design across Hyderabad, Bengaluru, Pune, and India Remote)
4. **Naukri.com** (Leading Indian portal for Hyderabad, Telangana, and FinTech design roles)
5. **Indeed India** (Aggregated tech hub openings across India)
6. **Instahyre** (Curated Indian unicorn pipelines: Swiggy, Razorpay, Cred, Zepto, Groww, Meesho)
7. **Foundit (Monster India)** (Enterprise design and product engineering hiring)
8. **Hirist / IIMJobs** (Premium tech & product design recruitment)
9. **Cutshort** (Fast-growing Indian startups & AI ventures)
10. **Glassdoor India** (Verified openings with compensation benchmarks)
11. **Wellfound (AngelList)** (YC and venture-backed AI startups)
12. **Remotive** (International remote design API)
13. **Jobicy** (Remote design feeds)
14. **RemoteOK** (Global design board)
15. **WeWorkRemotely** (Design and product RSS feed)
16. **Arbeitnow** (European & international remote boards)

---

## 3. Step-by-Step Autonomous Workflow

### Step 1: 16-Portal Discovery & Deduplication
* Run discovery connectors across all 16 platforms.
* Deduplicate URLs against `data/jobs.db`.

### Step 2: 6-Dimension Weighted Scoring ($0 - 100$)
* **Skills Match (30%)**: Figma (design systems, auto-layout, tokens, prototyping), Wireframing, Light/Dark mode, User Research.
* **Experience Match (20%)**: Optimized for 1–3 and 2–4 years (Gnaneshwar has 2+ years experience).
* **Responsibilities Match (20%)**: User journeys, information architecture, component libraries, developer handoff.
* **Location & Work Mode (10%)**: Hyderabad (100%), Remote (100%), Hybrid India (90%).
* **Compensation (10%)**: Expected ₹8.5 LPA, Current ₹6 LPA.
* **Industry Relevance (10%)**: FinTech, Banking, Enterprise SaaS, AI & Digital Products.

### Step 3: Recruiter Outreach Email Drafting
* For every Tier 1 match (Score $\ge 85$), automatically generate:
  1. Recruiter Direct Pitch
  2. Design Lead / Hiring Manager Pitch
  3. Post-Application Follow-Up (Day 3-5)
* Save drafts to `data/drafts/` in both JSON and Markdown formats, viewable in the live dashboard.

### Step 4: Playwright Form Filling & Live Submission
* Launch Chromium via Playwright.
* Populate candidate profile fields from `data/profile.json`.
* Upload authentic resume `data/M_Gnaneshwar_Reddy_Resume.pdf`.
* If human verification OTP is triggered, hold session live and prompt candidate for OTP code.
* On confirmation, capture proof screenshot, update `data/jobs.db` to `Submitted`, and notify candidate.
