# Technical Architecture: Gnaneshwar AI – Autonomous Job Application Agent

## 1. System Overview & Objective

The **Gnaneshwar AI Job Application Automation System** extends and integrates with the **Paperclip** agent orchestration platform (`paperclipai/paperclip`) to create a dedicated, autonomous personal career agent for **Gnaneshwar Munukuri Reddy** (UI/UX & AI Product Designer, 2+ Years Experience, Hyderabad, India).

The system operates as an autonomous multi-agent pipeline that discovers relevant job listings, scores them against a master candidate profile, tailors resumes and cover letters, auto-fills application forms via Playwright browser automation, and enforces a **mandatory Human-in-the-Loop (HITL) approval gate** before final submission.

---

## 2. High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph Storage ["Master Profile & Storage Layer"]
        Profile["📄 data/profile.json<br/>(Master Candidate Profile)"]
        Prefs["⚙️ data/job_preferences.json<br/>(Weights, Thresholds & Blacklists)"]
        DB[("🗄️ SQLite database<br/>(jobs.db / application tracker)")]
    end

    subgraph PaperclipControl ["Paperclip Orchestration & Control Plane"]
        Scheduler["⏰ Heartbeat & Daily Routines<br/>(Scheduled Runs)"]
        AgentDef["📋 agent_definition.json<br/>(Role, Skills, Budget & Guardrails)"]
        SkillGuide["📜 SKILL.md<br/>(Autonomous SOP & Step Protocols)"]
        MCP["🔌 MCP Tool Server<br/>(mcp_server.py)"]
    end

    subgraph AgentPipeline ["Autonomous Agent Subsystems"]
        Discovery["🔍 1. Job Discovery Engine<br/>(Greenhouse, Lever, RemoteOK, WWR)"]
        Matcher["⚖️ 2. Weighted Scoring Engine<br/>(Skills 30%, Exp 20%, Resp 20%, Loc 10%, Comp 10%, Ind 10%)"]
        Tailor["✍️ 3. Resume & Cover Letter Customizer<br/>(Keyword Extraction & ATS PDF Generator)"]
        BrowserEngine["🌐 4. Playwright Browser Harness<br/>(Greenhouse & Lever Adapters)"]
    end

    subgraph ApprovalAndUI ["Control & Safety Gates"]
        HITLGate{"🛑 Mandatory Approval Gate<br/>(Zero Unapproved Submissions)"}
        Dashboard["🖥️ Enterprise SaaS Dashboard<br/>(Review Form, Diff, Docs & 1-Click Approve)"]
        Candidate["👤 Gnaneshwar (You)<br/>(Final Review & Sign-Off)"]
        Tracker["📊 Application Tracker & Daily Audit Reports"]
    end

    Scheduler --> AgentDef
    AgentDef --> SkillGuide
    SkillGuide --> MCP
    MCP --> Discovery

    Discovery -->|"Raw Jobs"| Matcher
    Matcher -->|"Score >= 70"| DB
    DB --> Tailor
    Profile --> Tailor
    Tailor -->|"Tailored PDF + Answers"| BrowserEngine
    BrowserEngine -->|"Draft Prepared + Form Preview"| HITLGate

    HITLGate -->|"Requires Approval"| Dashboard
    Dashboard --> Candidate
    Candidate -->|"Approve / Reject / Edit"| HITLGate
    HITLGate -->|"Approved"| BrowserEngine
    BrowserEngine -->|"Final Submit & Screenshot"| Tracker
    Tracker --> DB
```

---

## 3. Paperclip Reuse vs. New Capabilities

| Component | Paperclip Capability Reused | Custom Developed Module |
| :--- | :--- | :--- |
| **Orchestration** | Control plane agent definitions, heartbeat wakeups, cron routines. | Custom `SKILL.md` and agent runner targeting job discovery and application lifecycle. |
| **Tool Interface** | Model Context Protocol (MCP) tool integration. | Dedicated `mcp_server.py` exposing discovery, scoring, tailoring, and draft preparation. |
| **Safety & Governance** | Budget caps, token tracking, status monitoring. | Mandatory HITL pre-submission gate, company blacklisting (`UXINTERFACELY`), non-blocking risk classifier. |
| **Data & State** | Execution logging and status tracking. | Relational SQLite schema for job opportunities, match breakdowns, tailored files, and audit records. |
| **Execution Plane** | External process decoupling. | Playwright browser automation with resilient form-mapping adapters for Greenhouse, Lever, and Workday. |
| **Document Engine** | N/A | Dynamic ATS keyword optimizer and PDF/DOCX resume and cover letter builder. |

---

## 4. Multi-Agent Pipeline Specifications

### Agent 1: Job Discovery Engine (`src/agents/discovery/`)
* **Sources:** Public Greenhouse company boards, Lever API endpoints, RemoteOK, WeWorkRemotely, and compliant job portal feeds.
* **Target Queries:** `UI/UX Designer`, `UX Designer`, `Product Designer`, `UI Designer`, `Digital Product Designer`, `Interaction Designer`, `AI Product Designer`.
* **Experience Range Filter:** 1–3 years / 2–4 years. Avoid senior leadership roles (Principal, Director, VP).
* **Deduplication:** Hashed canonical job URLs stored in SQLite.

### Agent 2: Weighted Matching Engine (`src/agents/matching/`)
Evaluates opportunities across 6 precise criteria:
1. **Skills Match (30%)**: Figma, Design Systems, User Research, Prototyping, Wireframing, Light/Dark mode, AI design tools (Figma AI, Galileo AI, Midjourney).
2. **Experience Match (20%)**: Candidate has 2+ years experience. 1–3 and 2–4 years score 100%; entry-level or 5+ years scaled down.
3. **Responsibilities Match (20%)**: User journeys, IA, component libraries, developer handoff, cross-functional collaboration.
4. **Location & Work Mode (10%)**: Hyderabad (100%), Remote India/Worldwide (100%), Hybrid India (90%), Onsite outside Hyderabad (60%).
5. **Compensation (10%)**: Expected ₹8.5 LPA, Current ₹6 LPA.
6. **Industry Relevance (10%)**: FinTech, Banking, Enterprise SaaS, AI & Digital Products.

**Classification Tiers:**
* **85–100**: Excellent Match $\rightarrow$ Priority draft creation.
* **70–84**: Good Match $\rightarrow$ Standard draft creation.
* **55–69**: Possible Match $\rightarrow$ Logged for candidate review.
* **Below 55**: Low Match $\rightarrow$ Archived.

### Agent 3: Resume & Cover Letter Customizer (`src/agents/resume/` & `src/agents/cover_letter/`)
* Ingests full job description text and extracts primary ATS keywords.
* Optimizes professional summary and prioritizes relevant skills without altering true employment dates or inventing achievements.
* Produces tailored ATS-friendly PDF resumes in `output/tailored_resumes/` and matching cover letters in `output/cover_letters/`.

### Agent 4: Playwright Browser Automation Harness (`src/automation/`)
* Runs headless (or headed when requested for debugging) using isolated Chromium browser instances.
* Employs platform-specific adapters (`GreenhouseAdapter`, `LeverAdapter`) with robust selector fallbacks:
  - Text inputs: First Name, Last Name, Email, Phone, LinkedIn, Portfolio.
  - Dropdowns & Radios: Work authorization, Sponsorship, Gender, Veteran, Disability.
  - File upload: Direct file path attachment for generated resume PDF.
* Saves application form state as a draft and captures pre-submission screenshot.

### Agent 5: Mandatory Human-in-the-Loop (HITL) Gate (`src/approval/`)
* **Hard Rule:** No form is ever submitted without explicit candidate sign-off.
* Displays a side-by-side verification card:
  - Job details & Match score.
  - Form preview & answers filled.
  - Tailored resume and cover letter download/preview.
  - 1-Click `Approve & Submit`, `Edit Fields`, or `Reject`.
* Halts and alerts immediately if CAPTCHA, MFA, or OTP is encountered.

---

## 5. Security & Privacy Guarantees

1. `data/profile.json`, API credentials, and generated PDFs are excluded via `.gitignore`.
2. No personal candidate data is logged to public repositories or unauthenticated endpoints.
3. Current employer **UXINTERFACELY IT SOLUTIONS LLP** is strictly hardcoded into the global blacklist.
4. The system never accepts financial offers, signs legal documents, or pays recruitment fees.
