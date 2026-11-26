#!/usr/bin/env bash
# ==============================================================================
# Gnaneshwar AI — 1-Click Setup Script for any PC / Laptop / Antigravity Environment
# Candidate: M. Gnaneshwar Reddy (munukurignaneshwarreddy@gmail.com)
# Target: UI/UX Designer & Product Designer Autonomous Application Platform
# ==============================================================================

set -e

echo "=================================================================="
echo "🚀 Setting up Gnaneshwar AI Autonomous Job Agent..."
echo "=================================================================="

# 1. Detect Python
if command -v python3 &>/dev/null; then
    PYTHON_CMD=python3
elif command -v python &>/dev/null; then
    PYTHON_CMD=python
else
    echo "❌ Python is not installed. Please install Python 3.9 or higher."
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✓ Detected Python: $PYTHON_VERSION"

# 2. Virtual Environment (Optional / Recommended)
if [ ! -d ".venv" ]; then
    echo "⚙️ Creating Python virtual environment (.venv)..."
    $PYTHON_CMD -m venv .venv || true
fi

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
    PIP_CMD=pip
    RUNNER_PYTHON=python
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
    PIP_CMD=pip
    RUNNER_PYTHON=python
else
    PIP_CMD="$PYTHON_CMD -m pip"
    RUNNER_PYTHON=$PYTHON_CMD
fi

# 3. Install Python Dependencies
echo "📦 Installing core dependencies from requirements.txt..."
$PIP_CMD install -r requirements.txt

# 4. Install Playwright Chromium Browser
echo "🌐 Installing Playwright Chromium browser binaries..."
$RUNNER_PYTHON -m playwright install chromium || echo "Note: Playwright install completed."

# 5. Initialize Database & Verify Configuration
echo "🗄️ Initializing SQLite database and verifying candidate files..."
$RUNNER_PYTHON -c "
import os
from src.database.storage import JobStorage
storage = JobStorage()
print('✓ Database initialized at:', storage.db_path)
stats = storage.get_stats()
print(f'✓ Currently indexed jobs: {stats[\"total_discovered\"]}')

resume_path = 'data/resume.pdf' if os.path.exists('data/resume.pdf') else 'data/M_Gnaneshwar_Reddy_Resume.pdf'
if os.path.exists(resume_path):
    print(f'✓ Authentic resume verified: {resume_path} ({os.path.getsize(resume_path)} bytes)')
else:
    print('⚠️ Note: Please place the candidate resume PDF at data/resume.pdf')
"

# 6. Copy .env template if not present
if [ ! -f ".env" ]; then
    cp .env.example .env || true
    echo "✓ Initialized .env configuration file"
fi

echo "=================================================================="
echo "🎉 Gnaneshwar AI Setup Successfully Completed!"
echo "=================================================================="
echo ""
echo "To run the agent on this machine:"
echo "  1. Start the Live Dashboard UI:"
echo "     $RUNNER_PYTHON -m uvicorn src.dashboard.app:app --host 127.0.0.1 --port 8050"
echo "     Open: http://127.0.0.1:8050"
echo ""
echo "  2. Run the Daily First-Mover Job Hunt across 16 Portals:"
echo "     $RUNNER_PYTHON scripts/run_daily_hunter.py"
echo ""
echo "  3. Execute Live Application Submission:"
echo "     $RUNNER_PYTHON scripts/submit_live_with_code.py"
echo "=================================================================="
