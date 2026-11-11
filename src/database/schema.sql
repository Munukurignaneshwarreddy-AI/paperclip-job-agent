-- SQLite Database Schema for Gnaneshwar AI Job Application System

CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    job_title TEXT NOT NULL,
    job_url TEXT UNIQUE NOT NULL,
    application_url TEXT,
    portal_type TEXT, -- greenhouse, lever, remoteok, weworkremotely, custom
    location TEXT,
    work_mode TEXT, -- Remote, Hybrid, Onsite
    salary TEXT,
    required_experience TEXT,
    match_score INTEGER DEFAULT 0,
    match_tier TEXT, -- Excellent Match, Good Match, Possible Match, Low Match
    match_explanation TEXT,
    match_breakdown_json TEXT, -- JSON breakdown of 6 weights
    missing_qualifications TEXT,
    job_description TEXT,
    
    -- Status & Lifecycle
    status TEXT DEFAULT 'Discovered', 
    -- Discovered, Under Review, Excellent Match, Resume Prepared, Awaiting Approval,
    -- Applied, Assessment, Interview Scheduled, Interview Completed, Offer Received,
    -- Rejected, On Hold, Withdrawn
    
    -- Document paths
    resume_version_path TEXT,
    cover_letter_path TEXT,
    
    -- Recruiter & Interview info
    recruiter_name TEXT,
    recruiter_email TEXT,
    interview_date TEXT,
    follow_up_date TEXT,
    notes TEXT,
    next_action TEXT,
    
    -- Draft & Submission Metadata
    draft_saved_at TEXT,
    submitted_at TEXT,
    confirmation_screenshot_path TEXT,
    form_preview_json TEXT,
    
    -- Timestamps
    date_discovered TEXT NOT NULL,
    date_updated TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS application_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT,
    action TEXT NOT NULL,
    status TEXT NOT NULL,
    message TEXT,
    screenshot_path TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY(job_id) REFERENCES jobs(id)
);

CREATE TABLE IF NOT EXISTS question_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_hash TEXT UNIQUE NOT NULL,
    question_text TEXT NOT NULL,
    answer_text TEXT NOT NULL,
    category TEXT, -- EEO, WORK_AUTH, SALARY, PORTFOLIO, BEHAVIORAL
    risk_level TEXT, -- LOW, HIGH
    source TEXT, -- DEFAULT_PROFILE, USER_SUBMITTED, AI_GENERATED
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_score ON jobs(match_score);
CREATE INDEX IF NOT EXISTS idx_jobs_company ON jobs(company_name);
