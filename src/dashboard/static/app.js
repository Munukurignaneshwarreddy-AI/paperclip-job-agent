document.addEventListener("DOMContentLoaded", () => {
    let currentJobForApproval = null;

    // Tab Navigation
    const navItems = document.querySelectorAll(".nav-item");
    const tabPanes = document.querySelectorAll(".tab-pane");
    const currentTabTitle = document.getElementById("current-tab-title");
    const currentTabDesc = document.getElementById("current-tab-desc");

    const tabDescriptions = {
        "overview": { title: "Overview", desc: "Autonomous candidate orchestration & performance metrics" },
        "approval": { title: "Approval Center", desc: "Mandatory human-in-the-loop review before external submission" },
        "discovery": { title: "Job Discovery", desc: "Real-time indexed opportunities matched to your profile" },
        "applications": { title: "Application Tracker", desc: "Full lifecycle tracking from preparation to offer" },
        "profile": { title: "Candidate Profile", desc: "Verified master candidate profile and job boundaries" },
        "reports": { title: "Daily Reports", desc: "Daily search audit logs, match conversions, and exports" }
    };

    navItems.forEach(btn => {
        btn.addEventListener("click", () => {
            const tabId = btn.getAttribute("data-tab");
            navItems.forEach(b => b.classList.remove("active"));
            tabPanes.forEach(p => p.classList.remove("active"));

            btn.classList.add("active");
            document.getElementById(`tab-${tabId}`).classList.add("active");

            if (tabDescriptions[tabId]) {
                currentTabTitle.textContent = tabDescriptions[tabId].title;
                currentTabDesc.textContent = tabDescriptions[tabId].desc;
            }

            if (tabId === "approval") loadApprovalQueue();
            if (tabId === "discovery") loadDiscoveryJobs();
            if (tabId === "applications") loadTrackerJobs();
            if (tabId === "profile") loadProfile();
            if (tabId === "reports") loadReports();
        });
    });

    // Theme toggle
    document.getElementById("theme-toggle").addEventListener("click", () => {
        document.body.classList.toggle("light-theme");
    });

    // Load Overview Stats
    async function loadStats() {
        try {
            const res = await fetch("/api/stats");
            const data = await res.json();
            document.getElementById("stat-total").textContent = data.total_discovered || 0;
            document.getElementById("stat-good").textContent = (data.excellent_matches || 0) + (data.good_matches || 0);
            document.getElementById("stat-awaiting").textContent = data.awaiting_approval || 0;
            document.getElementById("stat-applied").textContent = data.applied || 0;
            document.getElementById("approval-badge").textContent = data.awaiting_approval || 0;
        } catch (e) {
            console.error("Error loading stats:", e);
        }
    }

    // Load Top Matches for Overview
    async function loadTopMatches() {
        try {
            const res = await fetch("/api/jobs?min_score=70&limit=6");
            const data = await res.json();
            const tbody = document.querySelector("#top-matches-table tbody");
            tbody.innerHTML = "";

            if (!data.jobs || data.jobs.length === 0) {
                tbody.innerHTML = `<tr><td colspan="5" style="text-align:center; color:#94a3b8;">No jobs found above 70% threshold.</td></tr>`;
                return;
            }

            data.jobs.forEach(j => {
                const tr = document.createElement("tr");
                tr.innerHTML = `
                    <td>
                        <strong>${escapeHtml(j.job_title)}</strong>
                        <div class="subtext">${escapeHtml(j.company_name)}</div>
                    </td>
                    <td>${escapeHtml(j.location || "Remote")}</td>
                    <td><strong style="color: #6366f1;">${j.match_score}%</strong></td>
                    <td><span class="chip chip-${j.match_score >= 85 ? 'excellent' : 'good'}">${j.match_tier}</span></td>
                    <td>
                        <button class="btn btn-sm btn-primary btn-prepare" data-id="${j.id}">⚡ Prepare Draft</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });

            document.querySelectorAll(".btn-prepare").forEach(btn => {
                btn.addEventListener("click", (e) => prepareDraft(e.target.getAttribute("data-id")));
            });
        } catch (e) {
            console.error("Error loading top matches:", e);
        }
    }

    // Prepare Draft Application Action
    async function prepareDraft(jobId) {
        try {
            const btn = document.querySelector(`button[data-id="${jobId}"]`);
            if (btn) { btn.textContent = "⏳ Preparing..."; btn.disabled = true; }

            const res = await fetch(`/api/jobs/${jobId}/prepare-draft`, { method: "POST" });
            const data = await res.json();

            if (data.success) {
                loadStats();
                alert(`✅ Draft prepared! Tailored resume and cover letter generated for ${data.job_id}. Review in Approval Center.`);
                // Switch to Approval Center
                document.querySelector('button[data-tab="approval"]').click();
            } else {
                alert(`Preparation error: ${data.message || "Failed"}`);
            }
        } catch (e) {
            alert(`Error preparing draft: ${e}`);
        }
    }

    // Load Approval Queue Cards
    async function loadApprovalQueue() {
        try {
            const res = await fetch("/api/approval-queue");
            const data = await res.json();
            const container = document.getElementById("approval-cards-container");
            container.innerHTML = "";

            if (!data.jobs || data.jobs.length === 0) {
                container.innerHTML = `
                    <div class="section-card" style="grid-column: 1 / -1; text-align: center; padding: 40px;">
                        <h3>🎉 No Applications Awaiting Approval</h3>
                        <p class="subtext" style="margin-top: 8px;">Select a top-matched job from Discovery or Overview and click 'Prepare Draft' to generate tailored applications.</p>
                    </div>
                `;
                return;
            }

            data.jobs.forEach(j => {
                const card = document.createElement("div");
                card.className = "section-card";
                card.innerHTML = `
                    <div class="card-header">
                        <div>
                            <h3>${escapeHtml(j.job_title)}</h3>
                            <span class="subtext">${escapeHtml(j.company_name)} • ${escapeHtml(j.location || "Remote")}</span>
                        </div>
                        <span class="chip chip-awaiting">Awaiting Sign-Off</span>
                    </div>
                    <div style="margin: 12px 0; font-size: 13px;">
                        <p><strong>Match Score:</strong> ${j.match_score}% (${j.match_tier})</p>
                        <p class="subtext" style="margin-top: 4px;">${escapeHtml(j.match_explanation || "")}</p>
                    </div>
                    <div style="display: flex; gap: 10px; margin-top: 16px;">
                        <button class="btn btn-secondary btn-review-modal" data-id="${j.id}">👁️ Review Application & Files</button>
                        <button class="btn btn-success btn-quick-approve" data-id="${j.id}">✓ Quick Approve</button>
                    </div>
                `;
                container.appendChild(card);
            });

            document.querySelectorAll(".btn-review-modal").forEach(b => {
                b.addEventListener("click", () => openApprovalModal(b.getAttribute("data-id")));
            });
            document.querySelectorAll(".btn-quick-approve").forEach(b => {
                b.addEventListener("click", () => approveApplication(b.getAttribute("data-id")));
            });
        } catch (e) {
            console.error("Error loading approval queue:", e);
        }
    }

    // Modal Handling
    const modal = document.getElementById("approval-modal");
    document.getElementById("modal-close").addEventListener("click", () => modal.classList.add("hidden"));

    async function openApprovalModal(jobId) {
        try {
            const res = await fetch(`/api/jobs/${jobId}`);
            const job = await res.json();
            currentJobForApproval = job;

            document.getElementById("modal-job-title").textContent = job.job_title;
            document.getElementById("modal-company").textContent = `${job.company_name} • ${job.location || 'Remote'}`;

            // Score card
            const scoreCard = document.getElementById("modal-score-card");
            scoreCard.innerHTML = `
                <div style="font-size: 22px; font-weight: 700; color: #6366f1;">${job.match_score}% Match</div>
                <div class="subtext" style="margin-top: 6px;">${escapeHtml(job.match_explanation || "")}</div>
            `;

            // Form preview
            const previewBox = document.getElementById("modal-form-preview");
            previewBox.innerHTML = "";
            let preview = job.form_preview || {};
            if (typeof preview === "string") {
                try { preview = JSON.parse(preview); } catch (e) {}
            }

            for (const [k, v] of Object.entries(preview)) {
                const row = document.createElement("div");
                row.className = "details-row";
                row.innerHTML = `<span style="color:#94a3b8;">${k}:</span><strong>${escapeHtml(String(v))}</strong>`;
                previewBox.appendChild(row);
            }

            // Cover letter text
            document.getElementById("modal-cover-text").value = job.cover_letter_text || "Cover letter drafted for this role.";

            // Resume link
            document.getElementById("modal-resume-filename").textContent = job.resume_version_path ? job.resume_version_path.split("/").pop() : "resume.pdf";
            document.getElementById("modal-resume-link").href = `/api/jobs/${jobId}/resume-file`;

            modal.classList.remove("hidden");
        } catch (e) {
            alert(`Error loading job details: ${e}`);
        }
    }

    // Approve & Reject Buttons in Modal
    document.getElementById("modal-btn-approve").addEventListener("click", async () => {
        if (!currentJobForApproval) return;
        await approveApplication(currentJobForApproval.id);
        modal.classList.add("hidden");
    });

    document.getElementById("modal-btn-reject").addEventListener("click", async () => {
        if (!currentJobForApproval) return;
        await rejectApplication(currentJobForApproval.id);
        modal.classList.add("hidden");
    });

    async function approveApplication(jobId) {
        if (!confirm("Are you sure you want to approve and submit this application?")) return;
        try {
            const res = await fetch(`/api/jobs/${jobId}/approve`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ candidate_confirmed: true })
            });
            const data = await res.json();
            if (data.success) {
                alert(`✅ Application approved! Status updated to 'Applied'.`);
                loadStats();
                loadApprovalQueue();
            } else {
                alert(`Approval failed: ${data.message}`);
            }
        } catch (e) {
            alert(`Error approving: ${e}`);
        }
    }

    async function rejectApplication(jobId) {
        try {
            const res = await fetch(`/api/jobs/${jobId}/reject`, { method: "POST" });
            const data = await res.json();
            if (data.success) {
                alert(`Job application dismissed.`);
                loadStats();
                loadApprovalQueue();
            }
        } catch (e) {
            alert(`Error rejecting: ${e}`);
        }
    }

    // Load Discovery Table
    async function loadDiscoveryJobs() {
        try {
            const search = document.getElementById("search-input").value;
            const status = document.getElementById("status-filter").value;
            const score = document.getElementById("score-filter").value;

            let url = `/api/jobs?limit=50`;
            if (search) url += `&query=${encodeURIComponent(search)}`;
            if (status) url += `&status=${encodeURIComponent(status)}`;
            if (score) url += `&min_score=${encodeURIComponent(score)}`;

            const res = await fetch(url);
            const data = await res.json();
            const tbody = document.querySelector("#discovery-table tbody");
            tbody.innerHTML = "";

            data.jobs.forEach(j => {
                const tr = document.createElement("tr");
                tr.innerHTML = `
                    <td><strong>${j.match_score}%</strong></td>
                    <td>
                        <strong>${escapeHtml(j.job_title)}</strong>
                        <div class="subtext">${escapeHtml(j.company_name)}</div>
                    </td>
                    <td>${escapeHtml(j.location || "Remote")}</td>
                    <td><span class="tag">${escapeHtml(j.portal_type || "greenhouse")}</span></td>
                    <td><span class="chip chip-${j.status === 'Applied' ? 'applied' : 'good'}">${escapeHtml(j.status)}</span></td>
                    <td>
                        <button class="btn btn-sm btn-secondary btn-prepare" data-id="${j.id}">Draft</button>
                        <a href="${escapeHtml(j.job_url)}" target="_blank" class="btn btn-sm btn-secondary">Open</a>
                    </td>
                `;
                tbody.appendChild(tr);
            });

            document.querySelectorAll("#discovery-table .btn-prepare").forEach(b => {
                b.addEventListener("click", () => prepareDraft(b.getAttribute("data-id")));
            });
        } catch (e) {
            console.error("Error loading discovery jobs:", e);
        }
    }

    document.getElementById("search-input").addEventListener("input", debounce(loadDiscoveryJobs, 300));
    document.getElementById("status-filter").addEventListener("change", loadDiscoveryJobs);
    document.getElementById("score-filter").addEventListener("change", loadDiscoveryJobs);

    // Load Tracker Table
    async function loadTrackerJobs() {
        try {
            const res = await fetch("/api/jobs?limit=50");
            const data = await res.json();
            const tbody = document.querySelector("#tracker-table tbody");
            tbody.innerHTML = "";

            data.jobs.forEach(j => {
                const tr = document.createElement("tr");
                tr.innerHTML = `
                    <td><strong>${escapeHtml(j.company_name)}</strong></td>
                    <td>${escapeHtml(j.job_title)}</td>
                    <td><span class="chip chip-${j.status === 'Applied' ? 'applied' : 'good'}">${escapeHtml(j.status)}</span></td>
                    <td>${j.resume_version_path ? `<a href="/api/jobs/${j.id}/resume-file" target="_blank" class="tag">PDF</a>` : `<span class="subtext">Pending</span>`}</td>
                    <td class="subtext">${j.date_updated ? j.date_updated.split('T')[0] : 'Today'}</td>
                    <td>${j.status === 'Awaiting Approval' ? `<button class="btn btn-sm btn-success" onclick="openApprovalModal('${j.id}')">Review</button>` : `<span class="subtext">Completed</span>`}</td>
                `;
                tbody.appendChild(tr);
            });
        } catch (e) {
            console.error("Error loading tracker:", e);
        }
    }

    // Load Profile
    async function loadProfile() {
        try {
            const res = await fetch("/api/profile");
            const data = await res.json();
            document.getElementById("p-name").textContent = data.personal_details?.display_name || "Gnaneshwar Reddy";
            document.getElementById("p-contact").innerHTML = `
                📧 ${data.personal_details?.email} | 📞 ${data.personal_details?.phone} | 📍 ${data.personal_details?.city}, ${data.personal_details?.country} | 
                <a href="${data.online_presence?.portfolio}" target="_blank" style="color:#6366f1;">Behance Portfolio</a>
            `;
            document.getElementById("p-summary").textContent = data.professional_summary;

            const prefs = document.getElementById("p-prefs");
            prefs.innerHTML = `
                <li><strong>Current CTC:</strong> ${data.job_search_preferences?.compensation?.current_ctc}</li>
                <li><strong>Expected CTC:</strong> ${data.job_search_preferences?.compensation?.expected_ctc}</li>
                <li><strong>Notice Period:</strong> ${data.work_authorization?.notice_period_text}</li>
                <li><strong>Relocation:</strong> ${data.job_search_preferences?.locations?.relocation}</li>
                <li><strong>Blacklisted:</strong> <span style="color:#ef4444;">${data.job_search_preferences?.blacklisted_companies?.join(', ')}</span></li>
            `;

            const skillsContainer = document.getElementById("p-skills");
            skillsContainer.innerHTML = "";
            const allSkills = [
                ...(data.skills?.design_tools || []),
                ...(data.skills?.ai_tools || []),
                ...(data.skills?.design_skills || [])
            ];
            allSkills.forEach(s => {
                const span = document.createElement("span");
                span.textContent = s;
                skillsContainer.appendChild(span);
            });
        } catch (e) {
            console.error("Error loading profile:", e);
        }
    }

    // Load Reports
    async function loadReports() {
        try {
            const res = await fetch("/api/reports/daily");
            const data = await res.json();
            const box = document.getElementById("report-summary-box");
            box.innerHTML = `
                <div style="font-size: 14px; line-height: 1.8;">
                    <p><strong>Report Date:</strong> ${data.date}</p>
                    <p><strong>Total Indexed Opportunities:</strong> ${data.stats.total_discovered}</p>
                    <p><strong>Eligible Opportunities (Score ≥ 70):</strong> ${data.stats.good_matches}</p>
                    <p><strong>Draft Applications Awaiting Sign-Off:</strong> ${data.stats.awaiting_approval}</p>
                    <p><strong>Submitted Applications (Confirmed):</strong> ${data.stats.applied}</p>
                </div>
            `;
        } catch (e) {
            console.error("Error loading reports:", e);
        }
    }

    document.getElementById("btn-download-csv").addEventListener("click", () => {
        window.open("/api/reports/export-csv", "_blank");
    });

    // Top action triggers
    document.getElementById("btn-trigger-discovery").addEventListener("click", async () => {
        alert("Discovery cycle triggered across Greenhouse, RemoteOK & WWR.");
        await fetch("/api/trigger-discovery", { method: "POST" });
        loadStats();
        loadDiscoveryJobs();
    });

    document.getElementById("btn-run-heartbeat").addEventListener("click", async () => {
        alert("Running Autonomous Paperclip Heartbeat...");
        await fetch("/api/trigger-heartbeat", { method: "POST" });
        loadStats();
        loadTopMatches();
    });

    // Helper functions
    function debounce(func, wait) {
        let timeout;
        return function(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), wait);
        };
    }

    function escapeHtml(text) {
        if (!text) return "";
        return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }

    // Initial Load
    loadStats();
    loadTopMatches();
});
