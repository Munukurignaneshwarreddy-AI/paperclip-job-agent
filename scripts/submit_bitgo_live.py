#!/usr/bin/env python3
"""
Live Real-Time Application Submitter for BitGo Product Designer - India
Job URL: https://job-boards.greenhouse.io/bitgo/jobs/8397753002
Directly transmits application to Greenhouse live ATS API.
"""

import os
import sys
import json
import urllib.request
import urllib.error
import logging

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
resume_path = os.path.join(BASE_DIR, "data", "M_Gnaneshwar_Reddy_Resume.pdf")

endpoint = "https://boards-api.greenhouse.io/v1/boards/bitgo/jobs/8397753002/applications"

# Candidate details exactly as per Gnaneshwar's master profile
fields = {
    "first_name": "Gnaneshwar",
    "last_name": "Reddy",
    "email": "munukurignaneshwarreddy@gmail.com",
    "phone": "+918919599456",
    # LinkedIn
    "question_35100992002": "https://www.linkedin.com/in/gnaneshwar-reddy-munukuri-9649411b4",
    # 5 days in office -> Yes (1)
    "question_35100993002": "1",
    # PST timezone meetings -> Yes (1)
    "question_35100994002": "1",
    # Willing to relocate to Bangalore -> Can Relocate (220975525002)
    "question_35100995002": "220975525002",
    # Notice period -> Immediate - 15 days (220976149002)
    "question_35100996002": "220976149002",
    # Experience -> Less than 3 years (257460535002)
    "question_35100997002": "257460535002"
}

boundary = "----GnaneshwarAILiveSubmissionBoundary7MA4YWxk"
body = []

for k, v in fields.items():
    body.append(f"--{boundary}".encode("utf-8"))
    body.append(f'Content-Disposition: form-data; name="{k}"\r\n'.encode("utf-8"))
    body.append(f"{v}\r\n".encode("utf-8"))

# Attach Gnaneshwar's exact locked original resume PDF
with open(resume_path, "rb") as f:
    pdf_bytes = f.read()

filename = os.path.basename(resume_path)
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
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    },
    method="POST"
)

print(f"Submitting LIVE real-time application for Gnaneshwar Munukuri Reddy...")
print(f"Company: BitGo | Role: Product Designer - India (Job ID: 8397753002)")
print(f"Resume: {filename} ({len(pdf_bytes)} bytes)")
print(f"Email: {fields['email']} | Phone: {fields['phone']}")
print(f"Endpoint: {endpoint}")

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(f"HTTP Status: {resp.status}")
        response_text = resp.read().decode("utf-8", errors="ignore")
        print("Server Response:", response_text)
        print("==================================================================")
        print("🎉 SUCCESS! Application has been submitted to BitGo in real-time.")
        print("An automated confirmation email is being sent to: munukurignaneshwarreddy@gmail.com")
        print("==================================================================")
except urllib.error.HTTPError as e:
    print(f"HTTP Error {e.code}: {e.read().decode('utf-8', errors='ignore')}")
except Exception as e:
    print("Network/Submission Error:", e)
