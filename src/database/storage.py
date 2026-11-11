import os
import sqlite3
import json
import uuid
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "jobs.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")

VALID_STATUSES = [
    "Discovered",
    "Under Review",
    "Excellent Match",
    "Resume Prepared",
    "Awaiting Approval",
    "Applied",
    "Assessment",
    "Interview Scheduled",
    "Interview Completed",
    "Offer Received",
    "Rejected",
    "On Hold",
    "Withdrawn"
]

class JobStorage:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = os.path.abspath(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
                conn.executescript(f.read())
            conn.commit()

    def save_job(self, job: Dict[str, Any]) -> bool:
        """
        Inserts or updates a job. Returns True if inserted, False if already exists.
        """
        now = datetime.now().isoformat()
        job_id = job.get("id") or f"job_{uuid.uuid4().hex[:12]}"
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, status FROM jobs WHERE job_url = ?", (job["job_url"],))
            existing = cursor.fetchone()

            if existing:
                # Update existing job details without overwriting advanced statuses
                cursor.execute("""
                    UPDATE jobs SET
                        company_name = ?,
                        job_title = ?,
                        application_url = COALESCE(?, application_url),
                        location = COALESCE(?, location),
                        work_mode = COALESCE(?, work_mode),
                        salary = COALESCE(?, salary),
                        required_experience = COALESCE(?, required_experience),
                        match_score = COALESCE(?, match_score),
                        match_tier = COALESCE(?, match_tier),
                        match_explanation = COALESCE(?, match_explanation),
                        match_breakdown_json = COALESCE(?, match_breakdown_json),
                        missing_qualifications = COALESCE(?, missing_qualifications),
                        job_description = COALESCE(?, job_description),
                        date_updated = ?
                    WHERE job_url = ?
                """, (
                    job.get("company_name"),
                    job.get("job_title"),
                    job.get("application_url"),
                    job.get("location"),
                    job.get("work_mode"),
                    job.get("salary"),
                    job.get("required_experience"),
                    job.get("match_score"),
                    job.get("match_tier"),
                    job.get("match_explanation"),
                    json.dumps(job.get("match_breakdown", {})) if job.get("match_breakdown") else None,
                    job.get("missing_qualifications"),
                    job.get("job_description"),
                    now,
                    job["job_url"]
                ))
                conn.commit()
                return False
            else:
                cursor.execute("""
                    INSERT INTO jobs (
                        id, company_name, job_title, job_url, application_url, portal_type,
                        location, work_mode, salary, required_experience, match_score, match_tier,
                        match_explanation, match_breakdown_json, missing_qualifications, job_description,
                        status, date_discovered, date_updated
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    job_id,
                    job.get("company_name"),
                    job.get("job_title"),
                    job["job_url"],
                    job.get("application_url", job["job_url"]),
                    job.get("portal_type", "custom"),
                    job.get("location", "Not specified"),
                    job.get("work_mode", "Remote"),
                    job.get("salary", "Competitive"),
                    job.get("required_experience", "2+ years"),
                    job.get("match_score", 0),
                    job.get("match_tier", "Discovered"),
                    job.get("match_explanation", ""),
                    json.dumps(job.get("match_breakdown", {})),
                    job.get("missing_qualifications", ""),
                    job.get("job_description", ""),
                    job.get("status", "Discovered"),
                    now,
                    now
                ))
                conn.commit()
                return True

    def get_job_by_id(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
            row = cursor.fetchone()
            if row:
                d = dict(row)
                if d.get("match_breakdown_json"):
                    try:
                        d["match_breakdown"] = json.loads(d["match_breakdown_json"])
                    except Exception:
                        d["match_breakdown"] = {}
                return d
            return None

    def get_job_by_url(self, url: str) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs WHERE job_url = ?", (url,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_jobs(self, status: Optional[str] = None, min_score: Optional[int] = None, limit: int = 100) -> List[Dict[str, Any]]:
        query = "SELECT * FROM jobs WHERE 1=1"
        params = []

        if status:
            query += " AND status = ?"
            params.append(status)
        if min_score is not None:
            query += " AND match_score >= ?"
            params.append(min_score)

        query += " ORDER BY match_score DESC, date_discovered DESC LIMIT ?"
        params.append(limit)

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            jobs = []
            for r in rows:
                d = dict(r)
                if d.get("match_breakdown_json"):
                    try:
                        d["match_breakdown"] = json.loads(d["match_breakdown_json"])
                    except Exception:
                        d["match_breakdown"] = {}
                jobs.append(d)
            return jobs

    def update_job_status(self, job_id: str, new_status: str, notes: Optional[str] = None) -> bool:
        if new_status not in VALID_STATUSES:
            raise ValueError(f"Invalid status '{new_status}'. Allowed: {VALID_STATUSES}")

        now = datetime.now().isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if new_status == "Applied":
                cursor.execute("""
                    UPDATE jobs SET status = ?, date_updated = ?, submitted_at = ?, notes = COALESCE(?, notes)
                    WHERE id = ?
                """, (new_status, now, now, notes, job_id))
            else:
                cursor.execute("""
                    UPDATE jobs SET status = ?, date_updated = ?, notes = COALESCE(?, notes)
                    WHERE id = ?
                """, (new_status, now, notes, job_id))
            
            # Log action
            cursor.execute("""
                INSERT INTO application_logs (job_id, action, status, message, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (job_id, "STATUS_CHANGE", new_status, notes or f"Status changed to {new_status}", now))
            
            conn.commit()
            return cursor.rowcount > 0

    def update_draft_details(self, job_id: str, resume_path: str, cover_letter_path: str, form_preview: Dict[str, Any], screenshot_path: Optional[str] = None) -> bool:
        now = datetime.now().isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE jobs SET 
                    resume_version_path = ?,
                    cover_letter_path = ?,
                    form_preview_json = ?,
                    confirmation_screenshot_path = COALESCE(?, confirmation_screenshot_path),
                    status = 'Awaiting Approval',
                    draft_saved_at = ?,
                    date_updated = ?
                WHERE id = ?
            """, (
                resume_path,
                cover_letter_path,
                json.dumps(form_preview),
                screenshot_path,
                now,
                now,
                job_id
            ))
            
            cursor.execute("""
                INSERT INTO application_logs (job_id, action, status, message, screenshot_path, created_at)
                VALUES (?, 'DRAFT_PREPARED', 'Awaiting Approval', 'Application draft prepared with tailored resume & form preview.', ?, ?)
            """, (job_id, screenshot_path, now))
            
            conn.commit()
            return cursor.rowcount > 0

    def get_stats(self) -> Dict[str, Any]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM jobs")
            total = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM jobs WHERE match_score >= 85")
            excellent = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM jobs WHERE match_score >= 70 AND match_score < 85")
            good = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM jobs WHERE status = 'Awaiting Approval'")
            awaiting_approval = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM jobs WHERE status = 'Applied'")
            applied = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM jobs WHERE status = 'Interview Scheduled' OR status = 'Interview Completed'")
            interviews = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM jobs WHERE status = 'Offer Received'")
            offers = cursor.fetchone()[0]

            return {
                "total_discovered": total,
                "excellent_matches": excellent,
                "good_matches": good,
                "awaiting_approval": awaiting_approval,
                "applied": applied,
                "interviews": interviews,
                "offers": offers
            }
