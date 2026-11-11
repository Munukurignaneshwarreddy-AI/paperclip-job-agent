import os
import sys
import json
import csv
import io
from datetime import datetime
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks, Query
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.database.storage import JobStorage
from src.agents.matching.weighted_scorer import WeightedScorer
from src.agents.discovery.discovery_manager import DiscoveryManager
from src.agents.outreach.email_drafter import EmailDrafter
from src.automation.automation_service import AutomationService
from src.automation.live_submitter import LiveGreenhouseSubmitter
from src.agents.runner import run_heartbeat

app = FastAPI(title="Gnaneshwar AI - Autonomous Job Search & Application Platform", version="1.0.0")

DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(DASHBOARD_DIR, "static")
TEMPLATES_DIR = os.path.join(DASHBOARD_DIR, "templates")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

storage = JobStorage()
scorer = WeightedScorer()
discovery_mgr = DiscoveryManager(storage=storage, scorer=scorer)
automation_svc = AutomationService(headless=True)
email_drafter = EmailDrafter()

class ApproveRequest(BaseModel):
    candidate_confirmed: bool = False
    notes: str = ""

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/stats")
async def get_stats():
    return storage.get_stats()

@app.get("/api/jobs")
async def list_jobs(
    status: str = Query(None),
    min_score: int = Query(None),
    query: str = Query(None),
    limit: int = Query(50)
):
    jobs = storage.get_jobs(status=status, min_score=min_score, limit=limit)
    if query:
        q_lower = query.lower()
        jobs = [
            j for j in jobs
            if q_lower in j.get("job_title", "").lower()
            or q_lower in j.get("company_name", "").lower()
            or q_lower in j.get("job_description", "").lower()
        ]
    return {"count": len(jobs), "jobs": jobs}

@app.get("/api/jobs/{job_id}")
async def get_job_detail(job_id: str):
    job = storage.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Load cover letter text if present
    if job.get("cover_letter_path") and os.path.exists(job["cover_letter_path"]):
        with open(job["cover_letter_path"], "r", encoding="utf-8") as f:
            job["cover_letter_text"] = f.read()

    return job

@app.get("/api/jobs/{job_id}/resume-file")
async def get_resume_pdf(job_id: str):
    job = storage.get_job_by_id(job_id)
    if not job or not job.get("resume_version_path"):
        raise HTTPException(status_code=404, detail="Resume PDF not found")
    path = job["resume_version_path"]
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Resume file does not exist on disk")
    return FileResponse(path, media_type="application/pdf", filename=os.path.basename(path))

@app.get("/api/approval-queue")
async def get_approval_queue():
    jobs = storage.get_jobs(status="Awaiting Approval", limit=50)
    return {"count": len(jobs), "jobs": jobs}

@app.post("/api/jobs/{job_id}/prepare-draft")
async def prepare_draft(job_id: str):
    res = automation_svc.prepare_application_draft(job_id)
    return res

@app.post("/api/jobs/{job_id}/approve")
async def approve_application(job_id: str, body: ApproveRequest):
    if not body.candidate_confirmed:
        raise HTTPException(status_code=400, detail="Explicit candidate confirmation is required.")

    job = storage.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Attempt live transmission to employer ATS
    original_resume = os.path.join(BASE_DIR, "data", "M_Gnaneshwar_Reddy_Resume.pdf")
    live_submitter = LiveGreenhouseSubmitter(resume_path=original_resume)
    
    candidate_profile = storage.get_job_by_id(job_id) or {}
    url = job.get("application_url") or job.get("job_url", "")
    
    live_result = live_submitter.submit_application(
        job_url=url,
        candidate_info={
            "first_name": "Gnaneshwar",
            "last_name": "Reddy",
            "email": "munukurignaneshwarreddy@gmail.com",
            "phone": "+918919599456",
            "location": "Hyderabad, India",
            "linkedin": "https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4",
            "portfolio": "https://www.behance.net/munukurreddy"
        }
    )

    notes = body.notes or f"Candidate approved. Live submission status: {live_result.get('status')}"
    storage.update_job_status(job_id, "Applied", notes=notes)

    return {
        "success": True,
        "status": "Applied",
        "live_submission": live_result,
        "message": f"Application approved. Live result: {live_result.get('message')}"
    }

@app.post("/api/jobs/{job_id}/reject")
async def reject_application(job_id: str):
    success = storage.update_job_status(job_id, "Rejected", notes="Dismissed by candidate in Approval Center.")
    if not success:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"success": True, "status": "Rejected", "message": f"Job {job_id} rejected."}

@app.get("/api/profile")
async def get_profile():
    profile_path = os.path.join(BASE_DIR, "data", "profile.json")
    if os.path.exists(profile_path):
        with open(profile_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

@app.get("/api/drafts")
async def get_all_drafts():
    """Returns all generated recruiter and hiring manager outreach drafts for review."""
    return {"count": len(email_drafter.list_all_drafts()), "drafts": email_drafter.list_all_drafts()}

@app.post("/api/drafts/generate/{job_id}")
async def generate_drafts(job_id: str):
    """Generates personalized recruiter outreach drafts for a specific job."""
    job = storage.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    res = email_drafter.generate_drafts_for_job(job)
    return {"success": True, "drafts": res}

@app.get("/api/reports/daily")
async def daily_report():
    stats = storage.get_stats()
    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "stats": stats
    }

@app.get("/api/reports/export-csv")
async def export_csv():
    jobs = storage.get_jobs(limit=500)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Company", "Job Title", "Location", "Match Score", "Match Tier",
        "Status", "Date Discovered", "Application URL"
    ])
    for j in jobs:
        writer.writerow([
            j.get("id"), j.get("company_name"), j.get("job_title"), j.get("location"),
            j.get("match_score"), j.get("match_tier"), j.get("status"),
            j.get("date_discovered"), j.get("job_url")
        ])
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=jobs_audit_{datetime.now().strftime('%Y%m%d')}.csv"}
    )

@app.post("/api/trigger-discovery")
async def trigger_discovery(background_tasks: BackgroundTasks):
    background_tasks.add_task(discovery_mgr.run_discovery_pipeline)
    return {"status": "started", "message": "Discovery pipeline triggered in background."}

@app.post("/api/trigger-heartbeat")
async def trigger_heartbeat(background_tasks: BackgroundTasks):
    background_tasks.add_task(run_heartbeat)
    return {"status": "started", "message": "Autonomous heartbeat runner triggered in background."}
