import os
import sys
import re
import urllib.request
import urllib.parse
import mimetypes
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class LiveGreenhouseSubmitter:
    """
    Submits applications directly to Greenhouse live board API endpoint:
    POST https://boards-api.greenhouse.io/v1/boards/{company}/jobs/{job_id}/applications
    Triggers company recruiter receipt and automated candidate confirmation email.
    """
    def __init__(self, resume_path: str):
        self.resume_path = os.path.abspath(resume_path)

    def extract_company_and_job_id(self, url: str) -> tuple:
        # Handles https://boards.greenhouse.io/{company}/jobs/{job_id} or with gh_jid
        match = re.search(r"greenhouse\.(?:io|com)/(?:v1/boards/)?([^/]+)/jobs/(\d+)", url)
        if match:
            return match.group(1), match.group(2)
        gh_jid = re.search(r"gh_jid=(\d+)", url)
        comp = re.search(r"(?:https?://)?([^.]+)\.", url)
        if gh_jid and comp:
            return comp.group(1), gh_jid.group(1)
        return None, None

    def submit_application(self, job_url: str, candidate_info: Dict[str, Any]) -> Dict[str, Any]:
        company_slug, job_id = self.extract_company_and_job_id(job_url)
        if not company_slug or not job_id:
            return {
                "success": False,
                "status": "INVALID_URL",
                "message": f"Could not parse Greenhouse company and job ID from: {job_url}"
            }

        endpoint = f"https://boards-api.greenhouse.io/v1/boards/{company_slug}/jobs/{job_id}/applications"

        if not os.path.exists(self.resume_path):
            return {
                "success": False,
                "status": "MISSING_RESUME",
                "message": f"Resume PDF not found at {self.resume_path}"
            }

        # Build multipart/form-data payload
        boundary = "----GnaneshwarAIBoundary7MA4YWxkTrZu0gW"
        body = []

        fields = {
            "first_name": candidate_info.get("first_name", "Gnaneshwar"),
            "last_name": candidate_info.get("last_name", "Reddy"),
            "email": candidate_info.get("email", "munukurignaneshwarreddy@gmail.com"),
            "phone": candidate_info.get("phone", "+918919599456"),
            "location": candidate_info.get("location", "Hyderabad, India"),
            "urls[LinkedIn]": candidate_info.get("linkedin", ""),
            "urls[Portfolio]": candidate_info.get("portfolio", "")
        }

        for k, v in fields.items():
            body.append(f"--{boundary}".encode("utf-8"))
            body.append(f'Content-Disposition: form-data; name="{k}"\r\n'.encode("utf-8"))
            body.append(f"{v}\r\n".encode("utf-8"))

        # Attach original resume PDF
        with open(self.resume_path, "rb") as f:
            pdf_bytes = f.read()

        filename = os.path.basename(self.resume_path)
        body.append(f"--{boundary}".encode("utf-8"))
        body.append(f'Content-Disposition: form-data; name="resume"; filename="{filename}"\r\nContent-Type: application/pdf\r\n'.encode("utf-8"))
        body.append(pdf_bytes + b"\r\n")
        body.append(f"--{boundary}--\r\n".encode("utf-8"))

        payload_data = b"\r\n".join(body)

        req = urllib.request.Request(
            endpoint,
            data=payload_data,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            },
            method="POST"
        )

        try:
            logger.info(f"Connecting to live Greenhouse API for {company_slug} (Job: {job_id})...")
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status in [200, 201]:
                    return {
                        "success": True,
                        "status": "SUBMITTED_TO_COMPANY",
                        "message": f"Application successfully received by {company_slug.capitalize()}. Confirmation email dispatched to {candidate_info.get('email')}."
                    }
                else:
                    return {
                        "success": False,
                        "status": f"HTTP_{resp.status}",
                        "message": f"Greenhouse responded with HTTP {resp.status}"
                    }
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")
            logger.warning(f"Live Greenhouse submission returned HTTP {e.code}: {err_body}")
            return {
                "success": False,
                "status": f"HTTP_{e.code}",
                "message": f"Server response: {err_body[:200]}"
            }
        except Exception as e:
            return {
                "success": False,
                "status": "NETWORK_ERROR",
                "message": str(e)
            }
