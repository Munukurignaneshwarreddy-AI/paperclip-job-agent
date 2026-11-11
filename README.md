# 🚀 Gnaneshwar AI — Autonomous Job Application Platform

[![Architecture: Paperclip Multi-Agent](https://img.shields.io/badge/Architecture-Paperclip%20Multi--Agent-6366f1.svg)](#architecture)
[![Candidate: M. Gnaneshwar Reddy](https://img.shields.io/badge/Candidate-M.%20Gnaneshwar%20Reddy-10b981.svg)](#candidate-profile)
[![Portals: 16 Active Platforms](https://img.shields.io/badge/Portals-16%20Supported-3b82f6.svg)](#16-supported-job-portals)
[![Verification: Human--in--the--Loop%20OTP](https://img.shields.io/badge/Verification-Human--in--the--Loop%20OTP-f59e0b.svg)](#rules-of-engagement)
[![Target: UI%2FUX%20%26%20Product%20Design](https://img.shields.io/badge/Target-UI%2FUX%20%26%20Product%20Design-ec4899.svg)](#target-roles)

An autonomous career automation and job application orchestration platform built on the **Paperclip agent architecture** for **M. Gnaneshwar Reddy** (UI/UX Designer & Product Designer, 2+ Years Experience, Hyderabad, India).

The system continuously discovers new design openings across **16 global and Indian job portals**, scores them using a **6-dimension weighted engine**, generates personalized recruiter outreach email drafts, and executes **real-time live applications via Playwright Chromium** with a human-in-the-loop OTP verification gateway.

---

## 🎯 Target Candidate Profile

* **Candidate:** M. Gnaneshwar Reddy
* **Email:** `munukurignaneshwarreddy@gmail.com`
* **Phone:** `+91 89195 99456`
* **Location:** Hyderabad, Telangana, India (Open to Remote / Hybrid / Relocation)
* **Education:** CMR Institute of Technology — Bachelor's Degree (2021 – 2024)
* **Experience:** 2+ Years in UI/UX Design, Design Systems, Mobile & Web Product Interfaces
* **Core Toolkit:** Figma (Design Tokens, Auto-Layout, Variants, Interactive Prototyping), Heuristic Evaluation, User Journey Mapping, Developer Handoff
* **Current CTC:** ₹6 LPA | **Expected CTC:** ₹8.5 LPA
* **Notice Period:** Immediate to 15 Days
* **LinkedIn:** [linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4](https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4)
* **Resume:** Authentic [`data/M_Gnaneshwar_Reddy_Resume.pdf`](data/M_Gnaneshwar_Reddy_Resume.pdf) *(strictly locked and submitted unaltered)*

---

## 🛡️ Operating Rules & Rules of Engagement

1. **Email Outreach — Draft Only:**
   The agent **never** accesses personal email accounts or dispatches emails automatically. All recruiter pitches, hiring manager notes, and follow-ups are drafted in `data/drafts/` for candidate review, personalization, and manual dispatch.
2. **Authentication — Human-in-the-Loop OTP:**
   When ATS portals (Greenhouse, Lever, LinkedIn, etc.) trigger anti-bot email verification or 2FA, the live browser session stays open for up to 15 minutes. The candidate supplies the OTP via chat or `data/otp_input.txt`, and the system submits immediately.
3. **Resume Integrity Lock:**
   Only the candidate's authentic uploaded resume PDF (`data/M_Gnaneshwar_Reddy_Resume.pdf`) is submitted. The agent never alters, rewrites, or fabricates candidate credentials.
4. **First-Mover Daily Hunting:**
   The daily crawler monitors fresh job postings (< 24 hours old) across all 16 portals every day to ensure first-mover advantage.
5. **Blacklist Protection:**
   The candidate's current employer, **`UXInterfacely IT Solutions LLP`**, is permanently blocked in the scoring rules.

---

## 🌐 16 Supported Job Portals

| Category | Platforms | Description |
| :--- | :--- | :--- |
| **Direct ATS Boards** | **Greenhouse**, **Lever** | 45+ top global tech companies (Figma, Canva, Stripe, Miro, Datadog, Reddit, BitGo, Atlassian, Postman) |
| **Indian Tech Portals** | **LinkedIn India**, **Naukri**, **Indeed India**, **Foundit** | Comprehensive coverage for Hyderabad, Bengaluru, Pune, Gurgaon, and India Remote |
| **Unicorn & Startup Hubs** | **Instahyre**, **Cutshort**, **Hirist / IIMJobs** | Curated hiring pipelines for Swiggy, Razorpay, Cred, Zepto, Groww, Meesho, LeadSquared |
| **Global Remote & Design** | **Wellfound (AngelList)**, **RemoteOK**, **WeWorkRemotely**, **Remotive**, **Jobicy**, **Arbeitnow**, **Glassdoor** | International remote design contracts, YC startups, and European tech hubs |

---

## 📊 Live Submission Proof (BitGo Example)

The system successfully completed live submission to **BitGo** for **Product Designer - India** on modern Greenhouse (`job-boards.greenhouse.io`):

![BitGo Confirmation](reports/screenshots/bitgo_submitted_success.png)

* **Confirmation URL:** `https://job-boards.greenhouse.io/bitgo/jobs/8397753002/confirmation`
* **Status:** Application officially received by BitGo ATS; confirmation email dispatched to `munukurignaneshwarreddy@gmail.com`.
* **Receipt:** [Full Verification Audit Trail](docs/INSTALLATION.md)

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Discovery ["16-Portal Discovery Engine"]
        GH[Greenhouse ATS]
        LEV[Lever ATS]
        LI[LinkedIn Jobs]
        NK[Naukri.com]
        IND[Indeed India]
        INST[Instahyre Unicorns]
        FND[Foundit Monster]
        HIR[Hirist / IIMJobs]
        CUT[Cutshort AI]
        GLS[Glassdoor]
        REM[RemoteOK / WWR / Remotive]
    end

    subgraph Intelligence ["Matching & Outreach Engine"]
        DB[(SQLite jobs.db)]
        Scorer["6-Dimension Weighted Scorer<br/>(Skills 30%, Exp 20%, Resp 20%, Loc 10%, Comp 10%, Ind 10%)"]
        Drafter["Email Outreach Drafter<br/>(Recruiter, Hiring Lead & Follow-Up)"]
    end

    subgraph Automation ["Playwright Execution & UI"]
        Hunter["Daily First-Mover Hunter"]
        Browser["Playwright Chromium Browser"]
        OTP["Human-in-the-Loop OTP Gateway<br/>(15-Minute Persistent Session)"]
        Dashboard["Obsidian SaaS Dashboard<br/>(FastAPI on Port 8050)"]
    end

    Discovery --> Scorer
    Scorer --> DB
    DB --> Hunter
    Hunter --> Drafter
    Hunter --> Browser
    Browser --> OTP
    OTP --> DB
    DB --> Dashboard
```

---

## ⚡ Fast Setup on Any PC / Laptop

### 1. Clone & Setup
```bash
git clone https://github.com/<YOUR_USERNAME>/paperclip-job-agent.git
cd paperclip-job-agent
chmod +x setup.sh
./setup.sh
```

### 2. Launch Live Dashboard
```bash
python3 -m uvicorn src.dashboard.app:app --host 127.0.0.1 --port 8050
```
Open **`http://127.0.0.1:8050`** to access the Approval Center, 16-portal crawler, and email outreach drafts.

### 3. Run Daily First-Mover Job Hunt
```bash
python3 scripts/run_daily_hunter.py
```

### 4. Live Submission with Verification
```bash
python3 scripts/submit_live_with_code.py
```

---

## 📁 Repository Structure

```text
paperclip-job-agent/
├── data/
│   ├── profile.json                     # Master candidate profile (Gnaneshwar Reddy)
│   ├── M_Gnaneshwar_Reddy_Resume.pdf    # Authentic candidate resume PDF
│   ├── job_preferences.json             # 6-dimension weights and blacklist rules
│   ├── jobs.db                          # SQLite database tracking 289+ jobs
│   └── drafts/                          # Generated recruiter outreach email drafts
├── docs/
│   ├── INSTALLATION.md                  # Complete cross-device installation guide
│   └── ARCHITECTURE.md                  # System technical documentation
├── paperclip/
│   └── agent_definition.json            # Paperclip multi-agent manifest
├── reports/
│   ├── daily_runs/                      # Daily job hunt reports (JSON & Markdown)
│   └── screenshots/                     # Pre-submission and confirmation proofs
├── scripts/
│   ├── run_daily_hunter.py              # Daily first-mover automated crawler
│   ├── submit_live_with_code.py         # Live submission script with OTP handshake
│   └── live_hunt_and_apply.py           # Multi-portal test runner
├── skills/
│   └── autonomous-job-application.md    # Antigravity skill definition
├── src/
│   ├── agents/
│   │   ├── daily_hunter.py              # First-mover daily coordinator
│   │   ├── discovery/                   # 16 portal connectors
│   │   ├── matching/                    # 6-dimension weighted scorer
│   │   ├── outreach/                    # Email drafting engine
│   │   └── runner.py                    # Paperclip heartbeat runner
│   ├── automation/
│   │   ├── browser/                     # Playwright Chromium manager
│   │   └── live_submitter.py            # Live ATS form submitter
│   └── dashboard/                       # Obsidian dark-mode FastAPI web UI
├── setup.sh                             # 1-click cross-platform setup script
├── requirements.txt                     # Pinned Python dependencies
└── README.md                            # Documentation
```

---

## 📜 License
Private & Confidential — Built exclusively for **M. Gnaneshwar Reddy**.
