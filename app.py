import copy
import io
import json
import os
from datetime import datetime
import pandas as pd
import qrcode
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------
# PAGE CONFIG & THEME-PROOF STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="MCM Engineering | Switchgear Scrum & ERP Bridge",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
        color: #ffffff !important;
        padding: 1.25rem 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        border-left: 6px solid #38bdf8;
    }
    .hero-banner h2 {
        margin: 0;
        font-size: 1.45rem;
        color: #ffffff !important;
    }
    .hero-banner p {
        margin: 0.35rem 0 0 0;
        font-size: 0.92rem;
        color: #e2e8f0 !important;
    }

    /* Guided Step-by-Step Banner (Theme-Proof) */
    .guide-banner {
        background-color: #eff6ff !important;
        color: #0f172a !important;
        border: 1px solid #93c5fd !important;
        border-left: 6px solid #2563eb !important;
        border-radius: 10px;
        padding: 0.95rem 1.15rem;
        margin-bottom: 1.1rem;
    }
    .guide-banner h4 {
        margin: 0 0 0.45rem 0;
        color: #1e3a8a !important;
        font-size: 1.02rem;
    }
    .guide-banner p, .guide-banner li, .guide-banner span {
        color: #0f172a !important;
        font-size: 0.91rem;
        line-height: 1.45;
    }
    .guide-banner strong {
        color: #1d4ed8 !important;
    }
    .step-pill {
        display: inline-block;
        background-color: #1d4ed8 !important;
        color: #ffffff !important;
        font-weight: 700;
        font-size: 0.76rem;
        padding: 2px 8px;
        border-radius: 999px;
        margin-right: 6px;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }

    /* Recognition & Appreciation Cards (Theme-Proof Gold/Emerald Accents) */
    .kudos-banner {
        background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%) !important;
        color: #0f172a !important;
        border: 1px solid #fcd34d !important;
        border-left: 6px solid #d97706 !important;
        border-radius: 10px;
        padding: 0.95rem 1.15rem;
        margin-bottom: 0.85rem;
    }
    .kudos-banner h4, .kudos-banner p, .kudos-banner div, .kudos-banner span {
        color: #0f172a !important;
    }
    .kudos-banner strong {
        color: #92400e !important;
    }
    .badge-pill {
        display: inline-block;
        background-color: #fef3c7 !important;
        color: #92400e !important;
        border: 1px solid #f59e0b;
        font-weight: 700;
        font-size: 0.76rem;
        padding: 2px 9px;
        border-radius: 999px;
        margin: 2px 4px 2px 0;
    }
    .shoutout-card {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #e2e8f0 !important;
        border-left: 4px solid #16a34a !important;
        border-radius: 8px;
        padding: 0.75rem 0.95rem;
        margin-bottom: 0.55rem;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06);
    }
    .shoutout-card div, .shoutout-card span, .shoutout-card strong {
        color: #0f172a !important;
    }

    /* AI Advisor & Synthesis Cards (Theme-Proof) */
    .ai-insight-box {
        background-color: #f0f9ff !important;
        color: #0f172a !important;
        border: 1px solid #7dd3fc !important;
        border-left: 6px solid #0284c7 !important;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-top: 0.6rem;
        margin-bottom: 0.85rem;
    }
    .ai-insight-box h4, .ai-insight-box p, .ai-insight-box li, .ai-insight-box span {
        color: #0f172a !important;
    }
    .ai-insight-box strong {
        color: #0369a1 !important;
    }

    /* Theme-Proof Light Cards */
    .role-card {
        background-color: #f8fafc !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px;
        padding: 1rem;
        height: 100%;
    }
    .role-card h3, .role-card h4, .role-card p, .role-card li, .role-card span, .role-card strong {
        color: #0f172a !important;
    }

    /* Active Designer Workbench Card */
    .workbench-card {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-left: 5px solid #0284c7 !important;
        border-radius: 10px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.65rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
    }
    .workbench-card h5, .workbench-card p, .workbench-card div, .workbench-card span {
        color: #0f172a !important;
    }
    .file-path-box {
        background-color: #f1f5f9 !important;
        color: #1e3a8a !important;
        border: 1px solid #cbd5e1;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 0.78rem;
        padding: 4px 8px;
        border-radius: 6px;
        margin: 5px 0;
        word-break: break-all;
    }
    .note-pulse-box {
        background-color: #fefce8 !important;
        color: #713f12 !important;
        border-left: 3px solid #eab308;
        padding: 5px 9px;
        border-radius: 5px;
        font-size: 0.82rem;
        margin-top: 5px;
    }

    /* Requirement / Product Owner Card (Theme-Proof) */
    .req-card {
        background-color: #f8fafc !important;
        color: #0f172a !important;
        border: 2px solid #cbd5e1 !important;
        border-radius: 10px;
        padding: 0.85rem;
        margin-bottom: 0.45rem;
    }
    .req-card-selected {
        background-color: #eff6ff !important;
        border: 2px solid #2563eb !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.16);
    }
    .req-card-title {
        font-weight: 800;
        font-size: 0.92rem;
        color: #0f172a !important;
        margin: 0.25rem 0;
    }
    .req-card-sub {
        font-size: 0.8rem;
        color: #334155 !important;
    }

    /* Kanban Swimlane Headers & Cards (Theme-Proof) */
    .kanban-col-header {
        background-color: #1e293b !important;
        color: #ffffff !important;
        padding: 0.55rem 0.75rem;
        border-radius: 8px;
        font-weight: 700;
        font-size: 0.85rem;
        margin-bottom: 0.6rem;
        border-top: 4px solid #38bdf8;
        text-align: center;
    }
    .kanban-card {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-left: 5px solid #2563eb !important;
        border-radius: 8px;
        padding: 0.75rem;
        margin-bottom: 0.5rem;
        box-shadow: 0 2px 5px rgba(15, 23, 42, 0.08);
    }
    .kanban-card-focus {
        border-left: 5px solid #d97706 !important;
        background-color: #fffbeb !important;
    }
    .kanban-card-done {
        border-left: 5px solid #16a34a !important;
        background-color: #f0fdf4 !important;
    }
    .kanban-card-blocked {
        border-left: 5px solid #dc2626 !important;
        background-color: #fffafb !important;
    }
    .kanban-card-title {
        font-weight: 700;
        font-size: 0.88rem;
        color: #0f172a !important;
        margin-bottom: 0.25rem;
    }
    .kanban-card-meta {
        font-size: 0.78rem;
        color: #334155 !important;
        margin-bottom: 0.35rem;
    }
    .owner-chip {
        display: inline-block;
        background-color: #e0e7ff !important;
        color: #1e3a8a !important;
        font-weight: 700;
        font-size: 0.75rem;
        padding: 2px 8px;
        border-radius: 999px;
        margin-bottom: 0.35rem;
    }
    .handoff-chip {
        display: inline-block;
        background-color: #fef3c7 !important;
        color: #92400e !important;
        border: 1px solid #fcd34d;
        font-weight: 700;
        font-size: 0.74rem;
        padding: 2px 8px;
        border-radius: 6px;
        margin-top: 3px;
    }
    .handoff-chip-done {
        background-color: #dcfce7 !important;
        color: #166534 !important;
        border: 1px solid #86efac;
    }
    .pts-chip {
        display: inline-block;
        background-color: #f1f5f9 !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1;
        font-weight: 700;
        font-size: 0.73rem;
        padding: 1px 7px;
        border-radius: 6px;
        margin-left: 4px;
    }

    /* Theme-Proof SMART Goal Box */
    .smart-box {
        background-color: #f1f5f9 !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-left: 5px solid #2563eb !important;
        padding: 0.85rem 1rem;
        border-radius: 8px;
        font-size: 0.92rem;
        line-height: 1.55;
        margin-top: 0.4rem;
    }
    .smart-box strong {
        color: #1e3a8a !important;
    }
    .smart-box div {
        color: #0f172a !important;
        margin-bottom: 0.25rem;
    }

    /* High-Contrast Status Badges */
    .blocker-badge {
        display: inline-block;
        background-color: #fee2e2 !important;
        color: #991b1b !important;
        border: 1px solid #fca5a5;
        padding: 2px 8px;
        border-radius: 12px;
        font-weight: 700;
        font-size: 0.74rem;
        margin-top: 4px;
    }
    .ready-badge {
        display: inline-block;
        background-color: #dcfce7 !important;
        color: #166534 !important;
        border: 1px solid #86efac;
        padding: 2px 8px;
        border-radius: 12px;
        font-weight: 700;
        font-size: 0.74rem;
        margin-top: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# MCM-TAILORED STAGES, TASK CATEGORIES & DAILY LANES
# ---------------------------------------------------------
MCM_ARENA_STAGES = [
    "1. Contract & Spec Intake",
    "2. Long-Lead BOM Release (ERP)",
    "3. Submittal & 3-Line Engineering",
    "4. Peer QC & Mechanical Sync",
    "5. Customer / EOR Approval",
    "6. Released to Enoch Fab",
]

DESIGNER_DAILY_LANES = [
    "Available Daily Tasks (Ready to Pull)",
    "Today's Focus (In Progress)",
    "Done & Passed to Next MCM Team",
]

TASK_CATEGORIES = [
    "3-Line & Protection Schematics",
    "ERP BOM & SKU Export",
    "Mechanical Clearance & Layout",
    "Peer QC & Interlock Verification",
    "Spec Intake & Symbol Triage",
]

REWARD_CATALOG = [
    {"tier": "100 Pts", "reward": "☕ $25 Coffee / Lunch Gift Card", "desc": "Instant manager recognition for clean handoffs & peer help"},
    {"tier": "250 Pts", "reward": "🕒 4 Hours Paid Flex / Early-Friday PTO", "desc": "Earned through First-Pass Peer QC streaks & on-time BOM releases"},
    {"tier": "500 Pts", "reward": "🏆 $250 Quarterly Craftsmanship Spot Bonus + COO Spotlight", "desc": "Executive recognition for sustained quality, mentoring & innovation"},
]

# ---------------------------------------------------------
# HELPER FUNCTIONS: QR, GUIDES, VIDEO, TELEMETRY & RECOGNITION
# ---------------------------------------------------------
def make_qr_bytes(target_url: str) -> bytes:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(target_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def render_view_guide(title: str, purpose: str, steps: list[tuple[str, str]]):
    steps_html = "".join(
        f'<div style="margin-top:0.35rem;"><span class="step-pill">{step_label}</span> <span>{step_desc}</span></div>'
        for step_label, step_desc in steps
    )
    st.markdown(f"""
    <div class="guide-banner">
        <h4>🧭 {title}</h4>
        <p style="margin:0 0 0.45rem 0;"><strong>Why this view matters:</strong> {purpose}</p>
        {steps_html}
    </div>
    """, unsafe_allow_html=True)

def render_video_guide(expander_label: str, filename: str):
    with st.expander(expander_label, expanded=False):
        video_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
        if os.path.exists(video_path):
            st.video(video_path)
        else:
            st.info(
                f"Upload `{filename}` into the root folder of your GitHub repository "
                "(right alongside `app.py`) to enable video playback here."
            )

def get_req_task_stats(req_id: str) -> tuple[int, int]:
    tasks = [t for t in st.session_state.daily_tasks if t["req_id"] == req_id]
    done = sum(1 for t in tasks if t["status"] == DESIGNER_DAILY_LANES[2])
    return done, len(tasks)

def add_kudos_entry(from_person: str, to_engineer: str, badge: str, message: str, pts: int = 25):
    st.session_state.kudos_feed.insert(0, {
        "time": "Just Now",
        "from": from_person,
        "to": to_engineer,
        "badge": badge,
        "message": message,
        "pts": pts,
        "coo_approved": "Byron Black" in from_person,
    })
    for e in st.session_state.engineers:
        if e["name"] == to_engineer:
            e["kudos_pts"] = e.get("kudos_pts", 0) + pts
            if badge not in e["badges"]:
                e["badges"].append(badge)
    st.session_state.demo_dirty = True

def build_task_timing_df() -> pd.DataFrame:
    rows = copy.deepcopy(st.session_state.historical_task_logs)
    for t in st.session_state.daily_tasks:
        if t["status"] == DESIGNER_DAILY_LANES[2]:
            rows.append({
                "sprint": "Sprint 14 (Current)",
                "task_type": t["task_type"],
                "engineer": t["owner"].split(" (")[0],
                "est_hrs": float(t["est_hrs"]),
                "actual_hrs": float(t.get("actual_hrs", t["est_hrs"])),
            })
    df = pd.DataFrame(rows)
    grouped = (
        df.groupby("task_type", as_index=False)
        .agg(
            Completed_Tasks=("actual_hrs", "count"),
            Avg_Est_Hrs=("est_hrs", "mean"),
            Avg_Actual_Hrs=("actual_hrs", "mean"),
            Total_Actual_Hrs=("actual_hrs", "sum"),
        )
    )
    grouped["Avg_Est_Hrs"] = grouped["Avg_Est_Hrs"].round(1)
    grouped["Avg_Actual_Hrs"] = grouped["Avg_Actual_Hrs"].round(1)
    grouped["Variance_%"] = (((grouped["Avg_Actual_Hrs"] - grouped["Avg_Est_Hrs"]) / grouped["Avg_Est_Hrs"]) * 100).round(0).astype(int)
    grouped["Decision_Signal"] = grouped["Variance_%"].apply(
        lambda v: "🤖 High Automation Candidate" if v >= 20 else ("📚 Targeted Training / Template" if v >= 8 else "✅ On Target")
    )
    return grouped.sort_values(by="Variance_%", ascending=False)

def generate_ai_decision_response(question: str) -> str:
    q = question.lower()
    timing_df = build_task_timing_df()
    top_overrun = timing_df.iloc[0]
    hist_df = pd.DataFrame(st.session_state.sprint_history)
    latest_vel = hist_df.iloc[-1]["completed_points"]
    first_vel = hist_df.iloc[0]["completed_points"]
    vel_gain = int(round(((latest_vel - first_vel) / max(first_vel, 1)) * 100))

    total_cap = sum(e["capacity_hrs"] for e in st.session_state.engineers)
    total_assigned = sum(e["assigned_hrs"] for e in st.session_state.engineers)
    util_pct = int(round((total_assigned / max(total_cap, 1)) * 100))

    if "hire" in q or "headcount" in q or "capacity" in q or "people" in q:
        return f"""
        <h4>👥 Hiring & Capacity Recommendation (Based on Live Telemetry)</h4>
        <p><strong>Current Team Utilization:</strong> <strong>{util_pct}%</strong> ({total_assigned} of {total_cap} weekly engineering hours allocated) with sprint velocity up <strong>+{vel_gain}%</strong> ({first_vel} → {latest_vel} pts/sprint) since integrating the external symbol library workflow.</p>
        <ul>
            <li><strong>Immediate Action (Next 30 Days):</strong> Hold off on a reactive hire while automating <strong>{top_overrun['task_type']}</strong> (currently running <strong>+{top_overrun['Variance_%']}%</strong> over estimate), which frees roughly 10–12 hrs/week of existing team capacity.</li>
            <li><strong>Hiring Trigger Threshold:</strong> Once Enoch production volume pushes team utilization above <strong>88% for two consecutive sprints</strong> after automation, add a <strong>Design Engineer I/II</strong> focused on UL 891 / EUSERC packages so Ahmed Amin stays dedicated to 15kV/38kV medium-voltage lineups.</li>
        </ul>
        """
    elif "automat" in q or "script" in q or "process" in q or "python" in q:
        est_annual_saved = int(round(top_overrun["Total_Actual_Hrs"] * 10 * 0.65))
        return f"""
        <h4>🤖 Process Automation Recommendation (Highest ROI Target)</h4>
        <p><strong>Top Bottleneck Detected:</strong> <strong>{top_overrun['task_type']}</strong> is averaging <strong>{top_overrun['Avg_Actual_Hrs']} hrs</strong> vs. <strong>{top_overrun['Avg_Est_Hrs']} hrs</strong> estimated (<strong>+{top_overrun['Variance_%']}% overrun</strong>).</p>
        <ul>
            <li><strong>Recommended Automation:</strong> Build a Python / AutoCAD Electrical attribute-extraction script that pulls verified SKUs directly from the Master Symbol Library and validates them against Oracle ERP item numbers before Gate 1 release.</li>
            <li><strong>Projected Impact:</strong> Cuts manual BOM & wire-schedule prep by ~65%, recovering roughly <strong>~{est_annual_saved}+ engineering hours/year</strong> and reducing SKU mismatches on the Enoch shop floor.</li>
        </ul>
        """
    elif "train" in q or "coach" in q or "skill" in q:
        return f"""
        <h4>📈 Targeted Training & Cross-Training Recommendation</h4>
        <p><strong>Telemetry Insight:</strong> The team completes standard UL 891, EUSERC, and NEMA 3R enclosure layouts on schedule, while cycle times stretch when jobs require <strong>38kV protective relay coordination</strong> or <strong>multi-key Kirk interlock logic</strong>.</p>
        <ul>
            <li><strong>Cross-Discipline Pairing Plan:</strong> Pair <strong>Ignacio Paz Biolley</strong> (5/5 Mechanical Enclosure & Busbar Layout) and <strong>Victoire Mukose</strong> (Master CAD Library) with <strong>Ahmed Amin</strong> (5/5 LV/MV Power Systems) on Sprint 15's 38kV PDC lineup (<code>MCM-2604</code>) to build bench depth across electrical and mechanical subsystems.</li>
            <li><strong>Standardized Checklist:</strong> Roll out a 14-point Peer QC schematic & busbar clearance checklist across all projects to push first-pass QC accuracy above 95%.</li>
        </ul>
        """
    else:
        return f"""
        <h4>📊 Executive Sprint & Cycle-Time Summary</h4>
        <p>Across the last 4 sprints, team velocity improved <strong>+{vel_gain}%</strong> ({first_vel} → {latest_vel} story points) while Business Value delivered climbed from <strong>210 to 337</strong>.</p>
        <ul>
            <li><strong>Hiring Signal:</strong> Team is at <strong>{util_pct}%</strong> capacity—healthy, with room to absorb Q1 growth once repetitive BOM tasks are automated.</li>
            <li><strong>Automation Priority:</strong> Target <strong>{top_overrun['task_type']}</strong> (<strong>+{top_overrun['Variance_%']}%</strong> time variance) for automated Master Library → Oracle ERP export.</li>
            <li><strong>People & Craftsmanship Impact:</strong> First-pass Peer QC is at 91% with active peer recognition across Ahmed, Ignacio, and Victoire.</li>
        </ul>
        """

def render_recognition_and_rewards_panel(role_mode: str, current_sender: str):
    st.markdown("""
    <div class="kudos-banner">
        <h4>🏆 People-First Recognition & Craftsmanship Rewards</h4>
        <p style="margin:0;">
            <strong>People are the core of MCM Engineering:</strong> Great engineering isn't just moving fast—it's clean schematics,
            zero shop-floor RFIs, helping teammates, and reliable handoffs. Every completed milestone and peer shoutout builds
            toward real recognition and tangible rewards.
        </p>
    </div>
    """, unsafe_allow_html=True)

    eng_cols = st.columns(len(st.session_state.engineers), gap="medium")
    for idx, eng in enumerate(st.session_state.engineers):
        pts = eng.get("kudos_pts", 0)
        next_tier = 250 if pts < 250 else (500 if pts < 500 else 500)
        badges_html = "".join(f'<span class="badge-pill">{b}</span>' for b in eng.get("badges", []))
        with eng_cols[idx]:
            st.markdown(f"""
            <div class="role-card">
                <div style="font-weight:800; font-size:0.98rem;">👤 {eng['name']}</div>
                <div style="font-size:0.84rem; margin:4px 0;"><strong>Recognition Balance:</strong> {pts} Impact Pts &nbsp;|&nbsp; <strong>First-Pass QC:</strong> {eng.get('first_pass_qc', '94%')}</div>
                <div style="margin:6px 0;">{badges_html}</div>
                <div style="font-size:0.8rem; color:#334155;"><strong>Recent Highlight:</strong> {eng.get('highlight', '')}</div>
            </div>
            """, unsafe_allow_html=True)
            st.progress(min(pts / next_tier, 1.0), text=f"Reward Progress: {pts} / {next_tier} pts toward next reward tier")

    st.divider()
    c_wall, c_action = st.columns([1.35, 1.15], gap="large")

    with c_wall:
        st.markdown("#### 🌟 Live Team Appreciation & Recognition Wall")
        for k_idx, k in enumerate(st.session_state.kudos_feed[:6]):
            coo_tag = " &nbsp;🏅 <strong>COO Spot Award Endorsed</strong>" if k.get("coo_approved") else ""
            st.markdown(f"""
            <div class="shoutout-card">
                <div style="font-size:0.82rem;"><strong>{k['to']}</strong> &nbsp;<span class="badge-pill">{k['badge']}</span> <span class="pts-chip">+{k['pts']} pts</span>{coo_tag}</div>
                <div style="font-size:0.88rem; margin:4px 0;">"{k['message']}"</div>
                <div style="font-size:0.76rem; color:#475569;">Recognized by <strong>{k['from']}</strong> • {k['time']}</div>
            </div>
            """, unsafe_allow_html=True)

            if role_mode == "coo" and not k.get("coo_approved"):
                if st.button(f"🏅 Endorse & Approve +50 Pt COO Spot Bonus for {k['to'].split(' (')[0]}", key=f"coo_endorse_{k_idx}", use_container_width=True):
                    st.session_state.kudos_feed[k_idx]["coo_approved"] = True
                    st.session_state.kudos_feed[k_idx]["pts"] += 50
                    for e in st.session_state.engineers:
                        if e["name"] == k["to"]:
                            e["kudos_pts"] = e.get("kudos_pts", 0) + 50
                    st.session_state.demo_dirty = True
                    st.toast(f"COO Spot Award approved for {k['to']}!")
                    st.rerun()

    with c_action:
        st.markdown("#### 🙌 Send Peer Shoutout or Award Recognition")
        target_eng = st.selectbox(
            "Recognize Teammate:",
            [e["name"] for e in st.session_state.engineers],
            key=f"kudos_to_{role_mode}",
        )
        badge_choice = st.selectbox(
            "Recognition Category / Badge:",
            [
                "🎯 Zero-Redline Peer QC",
                "🤝 Teammate Unblocker",
                "⚡ On-Time ERP BOM Hero",
                "📚 Master Library Champion",
                "💡 Process Improvement Star",
            ],
            key=f"kudos_badge_{role_mode}",
        )
        pts_award = 50 if role_mode in ("manager", "coo") else 25
        msg_txt = st.text_input(
            "What did they do great?",
            placeholder="e.g., Caught a CT ratio mismatch before submittal and helped Ignacio finish on time",
            key=f"kudos_msg_{role_mode}",
        )
        btn_txt = f"🏆 Award Recognition (+{pts_award} Pts)" if role_mode in ("manager", "coo") else f"🙌 Send Peer Shoutout (+{pts_award} Pts)"
        if st.button(btn_txt, type="primary", use_container_width=True, key=f"kudos_btn_{role_mode}"):
            if msg_txt.strip():
                add_kudos_entry(
                    from_person=current_sender,
                    to_engineer=target_eng,
                    badge=badge_choice,
                    message=msg_txt.strip(),
                    pts=pts_award,
                )
                st.toast(f"Recognition posted for {target_eng}!")
                st.rerun()

        st.markdown("#### 🎁 MCM Engineering Reward Tiers")
        st.dataframe(pd.DataFrame(REWARD_CATALOG), use_container_width=True, hide_index=True)

def render_active_workbench_snapshot(viewer_key: str):
    st.markdown("#### 👀 Live Designer Workbench Pulse (Zero-Surveillance File & Checkpoint Visibility)")
    st.caption(
        "Shows what each designer is actively working on right now—including their project folder path, active CAD/BOM file revision, "
        "checkpoint progress, and latest 1-line note—without screen monitoring."
    )

    in_progress_tasks = [t for t in st.session_state.daily_tasks if t["status"] == DESIGNER_DAILY_LANES[1]]
    if not in_progress_tasks:
        st.info("No tasks currently in 'Today's Focus'. Pull a task in the Design Engineer view to see it appear here live!")
        return

    cols = st.columns(len(in_progress_tasks))
    for idx, task in enumerate(in_progress_tasks):
        checks = task.get("checkpoints", [])
        done_checks = sum(1 for c in checks if c["done"])
        total_checks = max(len(checks), 1)
        pct = int(round((done_checks / total_checks) * 100))
        short_owner = task["owner"].split(" (")[0]
        demo_link = f"{st.session_state.base_app_url.rstrip('/')}/?view=artifact&artifact={task['task_id']}"

        with cols[idx]:
            st.markdown(f"""
            <div class="workbench-card">
                <div><span class="owner-chip">👤 {short_owner}</span> <span class="pts-chip">{task['req_id']}</span> <span class="pts-chip">{pct}% Done</span></div>
                <div style="font-weight:700; font-size:0.9rem; margin-top:4px;">{task['title']}</div>
                <div class="file-path-box">📂 {task['folder_path']}<br>📄 <strong>{task['file_name']}</strong></div>
                <div style="font-size:0.78rem; margin-top:4px;"><strong>Checkpoints:</strong> {done_checks} of {len(checks)} complete</div>
                <div class="note-pulse-box">💬 <em>"{task.get('working_note', 'Working in Master Library.')}"</em></div>
            </div>
            """, unsafe_allow_html=True)
            st.progress(done_checks / total_checks)
            if st.button(f"🔍 Inspect Demo File ({task['file_name']})", key=f"{viewer_key}_open_art_{task['task_id']}", use_container_width=True):
                st.session_state.selected_artifact_id = task["task_id"]
                st.query_params["view"] = "artifact"
                st.query_params["artifact"] = task["task_id"]
                st.rerun()
            st.caption(f"Shareable Deep Link: `{demo_link}`")

def render_visual_arena_board(board_key: str, filter_owner: str = "All Designers"):
    items = st.session_state.backlog_items
    if filter_owner != "All Designers":
        visible_items = [i for i in items if i["owner"] == filter_owner]
    else:
        visible_items = items

    with st.expander("🖱️ Interactive Drag-and-Drop MCM Arena Board (Drag Cards Between Departments)", expanded=True):
        st.caption("Drag any switchgear requirement card into a new MCM arena column below to preview handoffs, or use the ◀ / ▶ buttons underneath to commit changes.")
        cards_json = json.dumps([
            {
                "id": i["id"],
                "title": i["title"],
                "owner": i["owner"].split(" (")[0],
                "pts": i["story_points"],
                "bv": i["business_value"],
                "stage": i["stage"],
                "blocker": i["blocker"],
                "tasks_done": get_req_task_stats(i["id"])[0],
                "tasks_total": get_req_task_stats(i["id"])[1],
            }
            for i in visible_items
        ])
        stages_json = json.dumps(MCM_ARENA_STAGES)

        dnd_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
            body {{ margin: 0; padding: 6px; background: #f1f5f9; }}
            .board {{
                display: grid;
                grid-template-columns: repeat(6, minmax(180px, 1fr));
                gap: 10px;
                overflow-x: auto;
                padding-bottom: 6px;
            }}
            .col {{
                background: #e2e8f0;
                border-radius: 10px;
                padding: 8px;
                min-height: 275px;
                border: 2px dashed transparent;
                transition: all 0.15s ease;
            }}
            .col.drag-over {{ background: #dbeafe; border-color: #2563eb; }}
            .col-head {{
                background: #0f172a;
                color: #ffffff;
                font-size: 11.5px;
                font-weight: 700;
                padding: 7px 8px;
                border-radius: 7px;
                margin-bottom: 8px;
                border-top: 3px solid #38bdf8;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .count-pill {{
                background: #1e3a8a;
                color: #93c5fd;
                padding: 1px 6px;
                border-radius: 999px;
                font-size: 10.5px;
            }}
            .card {{
                background: #ffffff;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                border-left: 4px solid #2563eb;
                border-radius: 8px;
                padding: 9px;
                margin-bottom: 8px;
                cursor: grab;
                box-shadow: 0 2px 4px rgba(15,23,42,0.08);
            }}
            .card:hover {{ transform: translateY(-2px); box-shadow: 0 5px 12px rgba(15,23,42,0.14); }}
            .card.blocked {{ border-left-color: #dc2626; background: #fffafa; }}
            .card-id {{ font-size: 10.5px; font-weight: 800; color: #1d4ed8; }}
            .card-title {{ font-size: 12px; font-weight: 700; color: #0f172a; margin: 3px 0 6px 0; line-height: 1.3; }}
            .chip-row {{ display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }}
            .owner {{
                background: #e0e7ff;
                color: #1e3a8a;
                font-size: 10.5px;
                font-weight: 700;
                padding: 2px 7px;
                border-radius: 999px;
            }}
            .meta {{
                background: #f1f5f9;
                color: #334155;
                font-size: 10px;
                font-weight: 700;
                padding: 2px 6px;
                border-radius: 5px;
            }}
            .blk {{
                margin-top: 6px;
                background: #fee2e2;
                color: #991b1b;
                font-size: 10px;
                font-weight: 700;
                padding: 3px 6px;
                border-radius: 5px;
            }}
            .toast {{
                position: fixed;
                bottom: 10px;
                right: 12px;
                background: #0f172a;
                color: #ffffff;
                padding: 6px 12px;
                border-radius: 8px;
                font-size: 11.5px;
                font-weight: 600;
                border-left: 4px solid #38bdf8;
                display: none;
            }}
        </style>
        </head>
        <body>
        <div class="board" id="board"></div>
        <div class="toast" id="toast"></div>
        <script>
            const stages = {stages_json};
            let cards = {cards_json};

            function showToast(msg) {{
                const t = document.getElementById("toast");
                t.textContent = msg;
                t.style.display = "block";
                clearTimeout(window._tTimer);
                window._tTimer = setTimeout(() => {{ t.style.display = "none"; }}, 2600);
            }}

            function render() {{
                const board = document.getElementById("board");
                board.innerHTML = "";
                stages.forEach((stage) => {{
                    const colCards = cards.filter(c => c.stage === stage);
                    const col = document.createElement("div");
                    col.className = "col";

                    col.addEventListener("dragover", e => {{ e.preventDefault(); col.classList.add("drag-over"); }});
                    col.addEventListener("dragleave", () => col.classList.remove("drag-over"));
                    col.addEventListener("drop", e => {{
                        e.preventDefault();
                        col.classList.remove("drag-over");
                        const cardId = e.dataTransfer.getData("text/plain");
                        const target = cards.find(c => c.id === cardId);
                        if (target && target.stage !== stage) {{
                            target.stage = stage;
                            render();
                            showToast("Moved " + target.id + " → " + stage);
                        }}
                    }});

                    const head = document.createElement("div");
                    head.className = "col-head";
                    head.innerHTML = `<span>${{stage}}</span><span class="count-pill">${{colCards.length}}</span>`;
                    col.appendChild(head);

                    colCards.forEach(c => {{
                        const card = document.createElement("div");
                        card.className = "card" + (c.blocker ? " blocked" : "");
                        card.draggable = true;
                        card.addEventListener("dragstart", e => e.dataTransfer.setData("text/plain", c.id));
                        card.innerHTML = `
                            <div class="card-id">${{c.id}} • BV ${{c.bv}} • Tasks ${{c.tasks_done}}/${{c.tasks_total}}</div>
                            <div class="card-title">${{c.title}}</div>
                            <div class="chip-row">
                                <span class="owner">👤 ${{c.owner}}</span>
                                <span class="meta">${{c.pts}} pts</span>
                            </div>
                            ${{c.blocker ? `<div class="blk">🚨 ${{c.blocker}}</div>` : ""}}
                        `;
                        col.appendChild(card);
                    }});

                    board.appendChild(col);
                }});
            }}
            render();
        </script>
        </body>
        </html>
        """
        components.html(dnd_html, height=325, scrolling=True)

    st.markdown("##### Live Synced MCM Arena Columns (1-Click Move & SMART Goal Details)")
    cols = st.columns(len(MCM_ARENA_STAGES))
    for s_idx, stage_name in enumerate(MCM_ARENA_STAGES):
        stage_items = [i for i in visible_items if i["stage"] == stage_name]
        with cols[s_idx]:
            st.markdown(
                f'<div class="kanban-col-header">{stage_name}<br><small>({len(stage_items)} active)</small></div>',
                unsafe_allow_html=True,
            )
            if not stage_items:
                st.caption("— Empty —")
            for item in stage_items:
                real_idx = next(idx for idx, x in enumerate(st.session_state.backlog_items) if x["id"] == item["id"])
                done_t, total_t = get_req_task_stats(item["id"])
                card_cls = "kanban-card kanban-card-blocked" if item["blocker"] else "kanban-card"
                short_owner = item["owner"].split(" (")[0]
                status_html = (
                    f'<div class="blocker-badge">🚨 {item["blocker"]}</div>'
                    if item["blocker"]
                    else f'<div class="ready-badge">✅ Daily Tasks: {done_t}/{total_t} Done</div>'
                )
                st.markdown(f"""
                <div class="{card_cls}">
                    <div class="kanban-card-title">{item['id']} — {item['title']}</div>
                    <div class="kanban-card-meta">Customer: {item['customer']}</div>
                    <div>
                        <span class="owner-chip">👤 {short_owner}</span>
                        <span class="pts-chip">{item['story_points']} pts</span>
                        <span class="pts-chip">BV {item['business_value']}</span>
                    </div>
                    {status_html}
                </div>
                """, unsafe_allow_html=True)

                b1, b2 = st.columns(2)
                if s_idx > 0:
                    if b1.button("◀ Back", key=f"{board_key}_prev_{item['id']}", use_container_width=True):
                        st.session_state.backlog_items[real_idx]["stage"] = MCM_ARENA_STAGES[s_idx - 1]
                        st.session_state.demo_dirty = True
                        st.toast(f"Moved {item['id']} → {MCM_ARENA_STAGES[s_idx - 1]}")
                        st.rerun()
                if s_idx < len(MCM_ARENA_STAGES) - 1:
                    if b2.button("Next ▶", key=f"{board_key}_next_{item['id']}", use_container_width=True):
                        st.session_state.backlog_items[real_idx]["stage"] = MCM_ARENA_STAGES[s_idx + 1]
                        st.session_state.demo_dirty = True
                        st.toast(f"Moved {item['id']} → {MCM_ARENA_STAGES[s_idx + 1]}")
                        st.rerun()

                with st.expander("📋 SMART Goal"):
                    s = item["smart"]
                    st.markdown(f"""
                    <div class="smart-box">
                        <div><strong>S:</strong> {s['S']}</div>
                        <div><strong>M:</strong> {s['M']}</div>
                        <div><strong>A:</strong> {s['A']}</div>
                        <div><strong>R:</strong> {s['R']}</div>
                        <div><strong>T:</strong> {s['T']}</div>
                    </div>
                    """, unsafe_allow_html=True)

def render_telemetry_and_ai_panel(panel_key: str):
    st.markdown("#### 📈 Multi-Sprint Velocity, Business Value & Task-Type Cycle Times")
    st.caption("Click the **❓** icon next to either chart below to see what the numbers mean for the COO and Engineering Manager, followed by AI's live synthesis of both metrics.")

    live_done_tasks = [t for t in st.session_state.daily_tasks if t["status"] == DESIGNER_DAILY_LANES[2]]
    sprint14_pts = 24 + (len(live_done_tasks) * 3)
    sprint14_bv = 265 + (len(live_done_tasks) * 18)

    hist_records = copy.deepcopy(st.session_state.sprint_history)
    hist_records[-1]["completed_points"] = sprint14_pts
    hist_records[-1]["business_value_delivered"] = sprint14_bv
    df_sprints = pd.DataFrame(hist_records)

    c_chart1, c_chart2 = st.columns(2, gap="large")
    with c_chart1:
        h1_col, p1_col = st.columns([5, 1])
        h1_col.markdown("**1. Sprint Velocity (Story Points Completed Over Time)**")
        with p1_col.popover("❓"):
            st.markdown("### 1. What Sprint Velocity Tells Us")
            st.markdown(
                "**Measures:** Sustainable engineering execution capacity—how much switchgear complexity "
                "(3-line schematics, relay coordination, Kirk interlocks, and BOM releases) the team reliably finishes each sprint."
            )
            st.markdown(
                "**🏢 What it tells Byron (COO):**\n"
                "* **Delivery & Shop-Floor Forecasting:** How many switchgear lineups Engineering can realistically release to Enoch fabrication over the next 4–8 weeks.\n"
                "* **Hiring Justification:** Objective proof to add a Design Engineer when order intake stays above rolling capacity for 2–3 sprints.\n"
                "* **Tool & Vendor ROI:** Confirms whether the external symbol library and automation tools actually boost output."
            )
            st.markdown(
                "**🧭 What it tells Wes (Manager):**\n"
                "* **Burnout Protection:** Prevents loading 50 points onto a 38-point team so Peer QC quality stays high.\n"
                "* **Early Bottleneck Alert:** A sudden dip flags missing customer specs or slow vendor symbol turnarounds before deadlines slip."
            )
        st.bar_chart(df_sprints.set_index("sprint")[["planned_points", "completed_points"]], height=230)

    with c_chart2:
        h2_col, p2_col = st.columns([5, 1])
        h2_col.markdown("**2. Business Value Delivered per Sprint**")
        with p2_col.popover("❓"):
            st.markdown("### 2. What Business Value Delivered Tells Us")
            st.markdown(
                "**Measures:** The strategic, financial, and schedule impact of completed engineering work—weighted by "
                "profit margin, liquidated-damages deadlines, key customer priority, and long-lead procurement acceleration."
            )
            st.markdown(
                "**🏢 What it tells Byron (COO):**\n"
                "* **Margin & Penalty Protection:** Ensures high-stakes orders (like a 15kV hyperscale lineup with daily liquidated damages) finish ahead of low-urgency panels.\n"
                "* **Cash-Flow & Long-Lead Speed:** Tracks how fast Engineering releases long-lead breakers/relays into Oracle ERP so Purchasing locks vendor slots early."
            )
            st.markdown(
                "**🧭 What it tells Wes (Manager):**\n"
                "* **Objective Prioritization:** Gives a clear, non-political rule for what enters the sprint first when Sales and Production both ask for priority.\n"
                "* **Senior vs. Junior Focus:** Keeps senior engineers focused on high-value complex jobs while pairing mid/junior engineers on standard builds."
            )
        st.line_chart(df_sprints.set_index("sprint")[["business_value_delivered"]], height=230)

    # Live AI Combined Synthesis of Chart 1 (Velocity) + Chart 2 (Business Value)
    first_pts = hist_records[0]["completed_points"]
    last_pts = hist_records[-1]["completed_points"]
    planned_last = hist_records[-1]["planned_points"]
    completion_pct = int(round((last_pts / max(planned_last, 1)) * 100))
    vel_growth = int(round(((last_pts - first_pts) / max(first_pts, 1)) * 100))

    first_bv = hist_records[0]["business_value_delivered"]
    last_bv = hist_records[-1]["business_value_delivered"]
    bv_growth = int(round(((last_bv - first_bv) / max(first_bv, 1)) * 100))
    bv_per_pt = round(last_bv / max(last_pts, 1), 1)

    timing_df = build_task_timing_df()
    top_overrun = timing_df.iloc[0]

    st.markdown(f"""
    <div class="ai-insight-box">
        <h4>🤖 AI Executive Synthesis: What Combined Velocity (#1) & Business Value (#2) Recommend</h4>
        <p style="margin-bottom:0.45rem;">
            <strong>Live Signal:</strong> Sprint Velocity climbed <strong>+{vel_growth}%</strong> ({first_pts} → <strong>{last_pts} pts</strong>, hitting <strong>{completion_pct}%</strong> of Sprint 14 plan)
            while Business Value Delivered rose <strong>+{bv_growth}%</strong> ({first_bv} → <strong>{last_bv} BV</strong>, averaging <strong>{bv_per_pt} BV per story point</strong>).
            Because Business Value is growing faster than raw story points, the team is not just working faster—they are prioritizing MCM's highest-margin, deadline-critical switchgear lineups first.
        </p>
        <ul style="margin:0;">
            <li><strong>1. Prioritization & Alignment (Keep Doing):</strong> Maintain current Business Value weighting—high-value hyperscale and utility orders (<code>MCM-2601</code>, <code>MCM-2604</code>) are capturing top engineering capacity without starving standard EUSERC builds.</li>
            <li><strong>2. Automation Action (Unlock +15% More Velocity):</strong> To push Sprint 15 velocity past <strong>42+ pts</strong> without adding overtime, automate <strong>{top_overrun['task_type']}</strong> (currently running <strong>+{top_overrun['Variance_%']}%</strong> over estimate) using Master Symbol Library → Oracle ERP auto-export.</li>
            <li><strong>3. Hiring & Capacity Trigger:</strong> Current velocity supports existing Enoch commitments cleanly; trigger a new <strong>Design Engineer I/II</strong> requisition once sustained demand exceeds <strong>44 pts/sprint</strong> for two consecutive sprints.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**3. Task-Type Cycle Time Tracker (Estimated vs. Actual Hours — Live Updated as Designers Complete Tasks)**")
    st.dataframe(timing_df, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("#### 💬 Ask the AI Engineering Operations Advisor a Specific Question")
    st.caption("Click a preset question or type your own question against the live Velocity, Business Value, and Cycle-Time telemetry:")

    q_cols = st.columns(4)
    if q_cols[0].button("👥 Should we hire more designers?", key=f"{panel_key}_q_hire", use_container_width=True):
        st.session_state[f"{panel_key}_ai_q"] = "Should we hire more Design Engineers based on current velocity and capacity?"
    if q_cols[1].button("🤖 What process should we automate?", key=f"{panel_key}_q_auto", use_container_width=True):
        st.session_state[f"{panel_key}_ai_q"] = "Which task type is taking longest over estimate and should be automated first?"
    if q_cols[2].button("📈 Where should we focus training?", key=f"{panel_key}_q_train", use_container_width=True):
        st.session_state[f"{panel_key}_ai_q"] = "What training or skill pairing does the team need most?"
    if q_cols[3].button("📚 Check External Library Impact", key=f"{panel_key}_q_lib", use_container_width=True):
        st.session_state[f"{panel_key}_ai_q"] = "How is the external symbol library team impacting sprint velocity?"

    default_q = st.session_state.get(
        f"{panel_key}_ai_q",
        "Which task type is taking longest over estimate and should be automated first?",
    )
    user_q = st.text_input("Ask a question about team velocity, task times, hiring, training, or automation:", value=default_q, key=f"{panel_key}_q_input")
    if user_q.strip():
        st.markdown(f'<div class="ai-insight-box">{generate_ai_decision_response(user_q)}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# DEFAULT SEED DATA (REAL MCM / LS ELECTRIC TEAM ROSTER)
# ---------------------------------------------------------
DEFAULT_ERP_CONFIG = {
    "system": "Oracle ERP / NetSuite (MCM Standard)",
    "endpoint_url": "https://erp-bridge.mcm-lselectric.internal/api/v2/ebom-sync",
    "auth_mode": "OAuth2 Token + TLS 1.3 Staging Queue",
    "auto_gate_check": True,
    "enforce_master_library": True,
}

DEFAULT_ENGINEERS = [
    {
        "name": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "capacity_hrs": 40,
        "assigned_hrs": 32,
        "velocity_avg": 18,
        "kudos_pts": 310,
        "first_pass_qc": "96%",
        "badges": ["🎯 Zero-Redline Peer QC", "🤝 Mentor & Unblocker", "⚡ LV/MV Power Systems"],
        "highlight": "Delivered 15kV DC3 long-lead breaker BOM ahead of schedule with zero Peer QC redlines.",
        "skills": {
            "LV/EUSERC (UL 891)": 5,
            "MV Metal-Clad (38kV)": 5,
            "Protective Relaying": 5,
            "Mech / Enclosure Layout": 3,
            "Master CAD Library": 4,
        },
        "growth_plan": "Lead 15kV/38kV protection & hardware development architecture while offloading custom symbol creation to the external symbol library team.",
        "tool_need": "Dual 32\" 4K monitors + pre-sprint symbol check on incoming MV specs",
    },
    {
        "name": "Ignacio Paz Biolley (Mechanical Eng & Technologist)",
        "capacity_hrs": 40,
        "assigned_hrs": 28,
        "velocity_avg": 14,
        "kudos_pts": 245,
        "first_pass_qc": "94%",
        "badges": ["🛠️ Enclosure & Busbar Pro", "⚡ On-Time Fab Handoff"],
        "highlight": "Standardized NEMA 3R enclosure cutouts, copper busbar phase clearances, and SolidWorks/DXF fabrication packages.",
        "skills": {
            "LV/EUSERC (UL 891)": 4,
            "MV Metal-Clad (38kV)": 3,
            "Protective Relaying": 2,
            "Mech / Enclosure Layout": 5,
            "Master CAD Library": 4,
        },
        "growth_plan": "Pair with Ahmed on 38kV sheltered-aisle PDC structural & busbar layouts; streamline CAD-to-shop-floor DXF releases.",
        "tool_need": "Automated SolidWorks-to-Oracle sheet-metal BOM & cutout template",
    },
    {
        "name": "Victoire Mukose (Design Engineer)",
        "capacity_hrs": 40,
        "assigned_hrs": 26,
        "velocity_avg": 12,
        "kudos_pts": 195,
        "first_pass_qc": "93%",
        "badges": ["📚 Master Library Champion", "🎯 Zero-Redline Peer QC"],
        "highlight": "Assembled 4000A EUSERC utility metering & UL 891 submittals using Master Library blocks with zero utility exceptions.",
        "skills": {
            "LV/EUSERC (UL 891)": 4,
            "MV Metal-Clad (38kV)": 3,
            "Protective Relaying": 3,
            "Mech / Enclosure Layout": 4,
            "Master CAD Library": 5,
        },
        "growth_plan": "Own Master Symbol Library SKU validation and UL 891 / EUSERC submittals while co-leading Peer QC on MV feeder lineups.",
        "tool_need": "1-click symbol request ticket routed to external ECAD library team",
    },
]

DEFAULT_KUDOS_FEED = [
    {
        "time": "2 hrs ago",
        "from": "Wes Johnson (Eng. Manager)",
        "to": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "badge": "🎯 Zero-Redline Peer QC",
        "message": "Cleanest 15kV Main-Tie-Main protection & Kirk interlock package this quarter—zero shop-floor RFIs.",
        "pts": 50,
        "coo_approved": True,
    },
    {
        "time": "Yesterday",
        "from": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "to": "Ignacio Paz Biolley (Mechanical Eng & Technologist)",
        "badge": "🛠️ Enclosure & Busbar Pro",
        "message": "Turned around the NEMA 3R gasket & louver DXF package ahead of schedule so Enoch fab stayed on track.",
        "pts": 25,
        "coo_approved": False,
    },
    {
        "time": "2 days ago",
        "from": "Ignacio Paz Biolley (Mechanical Eng & Technologist)",
        "to": "Victoire Mukose (Design Engineer)",
        "badge": "📚 Master Library Champion",
        "message": "Nailed the 4000A EUSERC utility metering section using Master Library blocks on the first pass.",
        "pts": 25,
        "coo_approved": False,
    },
]

DEFAULT_BACKLOG_ITEMS = [
    {
        "id": "MCM-2601",
        "title": "Hyperscale DC3 — 15kV Metal-Clad Main-Tie-Main Lineup",
        "customer": "Tier-1 Data Center Operator",
        "business_value": 98,
        "story_points": 8,
        "est_hours": 24,
        "owner": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "stage": "3. Submittal & 3-Line Engineering",
        "erp_synced": True,
        "library_compliant": True,
        "blocker": "",
        "smart": {
            "S": "Complete 15kV 3-line relay schematics, CT/PT sizing, and 6-key Kirk interlock schedule using Master Library blocks.",
            "M": "All 4 daily deliverable tasks completed with 0 Peer QC redlines & verified Oracle eBOM SKUs.",
            "A": "8 pts (4 daily tasks) scoped cleanly within sprint capacity.",
            "R": "Protects 14-week LS ELECTRIC vacuum breaker delivery window & avoids $15k/day liquidated damages.",
            "T": "Friday 2:00 PM (Sprint 14 Close)",
        },
    },
    {
        "id": "MCM-2602",
        "title": "Municipal Water Plant — 480V N3R Paralleling Switchgear",
        "customer": "Rocky Mountain Utility District",
        "business_value": 85,
        "story_points": 5,
        "est_hours": 16,
        "owner": "Ignacio Paz Biolley (Mechanical Eng & Technologist)",
        "stage": "2. Long-Lead BOM Release (ERP)",
        "erp_synced": False,
        "library_compliant": True,
        "blocker": "Waiting on customer EOR confirmation on generator PLC Modbus register map",
        "smart": {
            "S": "Release NEMA 3R enclosure steel BOM, sheet-metal cutouts, and long-lead Susol ACB hardware to Oracle ERP.",
            "M": "All 3 daily tasks completed with verified vendor SKUs and 0 manual BOM re-typing.",
            "A": "5 pts (3 daily tasks) paired with electrical relay check.",
            "R": "Prevents fabrication stall in Enoch Bay 2 next month.",
            "T": "Wednesday 4:00 PM",
        },
    },
    {
        "id": "MCM-2603",
        "title": "Commercial Solar BESS Skid — 4000A EUSERC Utility Metering",
        "customer": "Southwest Renewables EPC",
        "business_value": 74,
        "story_points": 3,
        "est_hours": 10,
        "owner": "Victoire Mukose (Design Engineer)",
        "stage": "3. Submittal & 3-Line Engineering",
        "erp_synced": True,
        "library_compliant": True,
        "blocker": "",
        "smart": {
            "S": "Assemble front elevation, copper busbar detail, and EUSERC utility CT compartment using Master Library blocks.",
            "M": "All 3 daily tasks completed with zero utility-code exceptions.",
            "A": "3 pts (3 daily tasks) leveraging pre-built EUSERC symbol assemblies.",
            "R": "Cuts submittal drafting time by ~25% and locks Q1 copper pricing.",
            "T": "Thursday 5:00 PM",
        },
    },
    {
        "id": "MCM-2604",
        "title": "Industrial Microgrid — 38kV Sheltered Aisle PDC",
        "customer": "National Distribution Partner",
        "business_value": 92,
        "story_points": 8,
        "est_hours": 26,
        "owner": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "stage": "1. Contract & Spec Intake",
        "erp_synced": False,
        "library_compliant": False,
        "blocker": "",
        "smart": {
            "S": "Audit incoming spec for non-standard 38kV relays, batch external symbol tickets, and lock mechanical footprint.",
            "M": "All 3 intake tasks completed before Sprint 15 drafting kickoff.",
            "A": "8 pts scoped for Sprint 15.",
            "R": "Prevents mid-sprint drafting delays on flagship LS ELECTRIC America project.",
            "T": "Next Tuesday 12:00 PM",
        },
    },
]

DEFAULT_DAILY_TASKS = [
    {
        "task_id": "T-101",
        "req_id": "MCM-2601",
        "owner": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "task_type": "ERP BOM & SKU Export",
        "title": "Export 15kV vacuum breaker & SEL relay long-lead BOM to Oracle ERP",
        "est_hrs": 4.0,
        "actual_hrs": 5.0,
        "next_arena": "Purchasing / Oracle ERP",
        "status": DESIGNER_DAILY_LANES[2],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2601_Hyperscale_DC3\02_ERP_BOM",
        "file_name": "MCM-2601_LongLead_eBOM_RevA.xlsx",
        "working_note": "Exported 12x 15kV vacuum breakers & SEL-751 relays from Master Library; validated SKUs in Oracle.",
        "checkpoints": [
            {"label": "Master Library SKUs verified", "done": True},
            {"label": "Long-lead breakers & relays exported", "done": True},
            {"label": "Oracle Gate 1 staging validated", "done": True},
        ],
        "sample_artifact": {
            "doc_type": "Validated Engineering BOM (eBOM → Oracle ERP Gate 1)",
            "revision": "Rev A — Released to Purchasing",
            "summary": "Auto-extracted from ECAD Master Symbol Library with zero manual SKU edits.",
            "rows": [
                {"Item": "1", "Part Number": "LS-VCB-15KV-1200A", "Description": "LS ELECTRIC 15kV Drawout Vacuum Circuit Breaker, 1200A, 40kA", "Qty": 4, "Lead Time": "14 Wks", "ERP Status": "✅ Verified"},
                {"Item": "2", "Part Number": "SEL-751A-01X", "Description": "Schweitzer Feeder Protection Relay w/ Arc-Flash & Modbus", "Qty": 4, "Lead Time": "10 Wks", "ERP Status": "✅ Verified"},
                {"Item": "3", "Part Number": "KIRK-KFL-6KEY-M1", "Description": "6-Key Mechanical Interlock Scheme (Main-Tie-Main)", "Qty": 1, "Lead Time": "6 Wks", "ERP Status": "✅ Verified"},
            ],
        },
    },
    {
        "task_id": "T-102",
        "req_id": "MCM-2601",
        "owner": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "task_type": "Mechanical Clearance & Layout",
        "title": "Verify busbar phase clearance & breaker cubicle footprint with Mechanical",
        "est_hrs": 4.0,
        "actual_hrs": 4.0,
        "next_arena": "Mechanical / Sheet-Metal",
        "status": DESIGNER_DAILY_LANES[2],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2601_Hyperscale_DC3\04_Mech_Layout",
        "file_name": "MCM-2601_Busbar_Clearance_RevB.pdf",
        "working_note": "Confirmed 7.5-inch phase-to-phase air clearance at 95kV BIL with Ignacio.",
        "checkpoints": [
            {"label": "2D/3D Master Library footprints placed", "done": True},
            {"label": "95kV BIL busbar phase clearance checked", "done": True},
            {"label": "Mechanical sign-off recorded", "done": True},
        ],
        "sample_artifact": {
            "doc_type": "Mechanical & Busbar Clearance Verification Sheet",
            "revision": "Rev B — Approved for Sheet Metal",
            "summary": "ANSI C37.20.2 15kV Metal-Clad cubicle envelope and copper main busbar clearance check.",
            "rows": [
                {"Check Item": "Main Bus Rating", "Spec Requirement": "2000A Tin-Plated Copper, 40kA Bracing", "Measured / Modeled": "2000A Dual 1/4\"x4\" Cu Bar", "Status": "✅ Pass"},
                {"Check Item": "Phase-to-Phase Air Gap", "Spec Requirement": "Min 7.5 in (95kV BIL)", "Measured / Modeled": "8.25 in Clear", "Status": "✅ Pass"},
                {"Check Item": "Shipping Split Alignment", "Spec Requirement": "Max 3 Cubicles per Section", "Measured / Modeled": "Splits at Cubicle 3 & 6", "Status": "✅ Pass"},
            ],
        },
    },
    {
        "task_id": "T-103",
        "req_id": "MCM-2601",
        "owner": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "task_type": "3-Line & Protection Schematics",
        "title": "Draft 3-line CT/PT protection schematics & 6-key Kirk interlock logic",
        "est_hrs": 6.0,
        "actual_hrs": 6.0,
        "next_arena": "Peer QC / Sr. Engineer",
        "status": DESIGNER_DAILY_LANES[1],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2601_Hyperscale_DC3\03_Schematics",
        "file_name": "MCM-2601_3Line_Protection_RevB.dwg",
        "working_note": "Master Library relay & CT blocks placed; finishing tie-breaker 86 lockout trip circuit before Peer QC.",
        "checkpoints": [
            {"label": "Master Library CT/PT & SEL-751 symbols placed", "done": True},
            {"label": "Main-Tie-Main 50/51 & 86 lockout trip logic wired", "done": True},
            {"label": "6-Key Kirk interlock sequence table verified", "done": False},
        ],
        "sample_artifact": {
            "doc_type": "15kV 3-Line Protection & Control Schematic (In Progress — 67%)",
            "revision": "Rev B (Working Draft)",
            "summary": "Live schematic metadata & interlock schedule extracted from AutoCAD Electrical.",
            "rows": [
                {"Sheet": "E-101", "Drawing Title": "15kV Incoming Main A & B 3-Line Metering/Relay", "Library Compliance": "100% Master Library", "Status": "✅ Complete"},
                {"Sheet": "E-102", "Drawing Title": "15kV Tie Breaker & Bus Differential (87B) Trip Logic", "Library Compliance": "100% Master Library", "Status": "✅ Complete"},
                {"Sheet": "E-103", "Drawing Title": "6-Key Kirk Interlock Sequence & DC Control Schematics", "Library Compliance": "100% Master Library", "Status": "🔄 Drafting (80%)"},
            ],
        },
    },
    {
        "task_id": "T-104",
        "req_id": "MCM-2601",
        "owner": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "task_type": "ERP BOM & SKU Export",
        "title": "Generate terminal block wire From/To schedule & final submittal packet",
        "est_hrs": 5.0,
        "actual_hrs": 5.0,
        "next_arena": "Customer Submittal Desk",
        "status": DESIGNER_DAILY_LANES[0],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2601_Hyperscale_DC3\05_Submittals",
        "file_name": "MCM-2601_Submittal_Binder_Draft.pdf",
        "working_note": "Queued next once E-103 interlock sheet finishes.",
        "checkpoints": [
            {"label": "Auto-generate terminal block From/To wire list", "done": False},
            {"label": "Compile PDF submittal package w/ cut sheets", "done": False},
        ],
        "sample_artifact": {
            "doc_type": "Customer Submittal & Wire From/To Schedule (Queued)",
            "revision": "Pre-Submittal Template",
            "summary": "Automated wire list & submittal cover binder ready to generate upon E-103 completion.",
            "rows": [
                {"Section": "Sec 1", "Deliverable": "Front Elevation & One-Line Diagram", "Source": "Master CAD Library", "Status": "⏳ Queued"},
                {"Section": "Sec 2", "Deliverable": "Terminal Block From/To Wire Schedule", "Source": "AutoCAD Electrical Export", "Status": "⏳ Queued"},
            ],
        },
    },
    {
        "task_id": "T-201",
        "req_id": "MCM-2602",
        "owner": "Ignacio Paz Biolley (Mechanical Eng & Technologist)",
        "task_type": "ERP BOM & SKU Export",
        "title": "Verify LS ELECTRIC Susol ACB & NEMA 3R enclosure SKUs in Master Library",
        "est_hrs": 4.0,
        "actual_hrs": 5.5,
        "next_arena": "Purchasing / Oracle ERP",
        "status": DESIGNER_DAILY_LANES[2],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2602_WaterPlant_480V\02_ERP_BOM",
        "file_name": "MCM-2602_Susol_ACB_BOM_RevA.xlsx",
        "working_note": "Matched all 6 Susol 2500A drawout air circuit breakers & N3R enclosure steel to Oracle ERP item numbers.",
        "checkpoints": [
            {"label": "LS ELECTRIC Susol ACB catalog codes verified", "done": True},
            {"label": "NEMA 3R walk-in enclosure steel BOM staged", "done": True},
        ],
        "sample_artifact": {
            "doc_type": "480V Paralleling Switchgear Long-Lead BOM",
            "revision": "Rev A — Staged for ERP",
            "summary": "LS ELECTRIC Susol ACB & NEMA 3R enclosure components mapped to Oracle SKUs.",
            "rows": [
                {"Item": "1", "Part Number": "LS-AN-25D3-2500A", "Description": "LS ELECTRIC Susol 2500A 3P Drawout Air Circuit Breaker, 65kA", "Qty": 6, "Lead Time": "12 Wks", "ERP Status": "✅ Verified"},
                {"Item": "2", "Part Number": "MCM-N3R-WALKIN-18FT", "Description": "NEMA 3R Powder-Coated Walk-In Switchgear Enclosure", "Qty": 1, "Lead Time": "8 Wks", "ERP Status": "✅ Verified"},
            ],
        },
    },
    {
        "task_id": "T-202",
        "req_id": "MCM-2602",
        "owner": "Ignacio Paz Biolley (Mechanical Eng & Technologist)",
        "task_type": "Mechanical Clearance & Layout",
        "title": "Release NEMA 3R gasket & louver sheet-metal cutout drawings",
        "est_hrs": 5.0,
        "actual_hrs": 5.0,
        "next_arena": "Mechanical / Sheet-Metal",
        "status": DESIGNER_DAILY_LANES[1],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2602_WaterPlant_480V\04_SheetMetal",
        "file_name": "MCM-2602_N3R_Cutouts_RevA.dxf",
        "working_note": "Adding filtered louver cutouts & heater thermostat mounting plate for Enoch fab shop.",
        "checkpoints": [
            {"label": "Perimeter N3R door gasket channels modeled", "done": True},
            {"label": "Filtered louver & space heater cutouts placed", "done": False},
        ],
        "sample_artifact": {
            "doc_type": "NEMA 3R Sheet-Metal & Louver Cutout Package (In Progress — 50%)",
            "revision": "Rev A (Working DXF)",
            "summary": "Sheet-metal flat-pattern and N3R weatherproofing details for Enoch fabrication.",
            "rows": [
                {"Drawing": "M-201", "Title": "N3R Roof Overhang & Drip Shield Assembly", "Format": "SolidWorks / DXF", "Status": "✅ Complete"},
                {"Drawing": "M-202", "Title": "Filtered Intake Louver & 500W Strip Heater Cutouts", "Format": "SolidWorks / DXF", "Status": "🔄 In Progress"},
            ],
        },
    },
    {
        "task_id": "T-203",
        "req_id": "MCM-2602",
        "owner": "Ignacio Paz Biolley (Mechanical Eng & Technologist)",
        "task_type": "3-Line & Protection Schematics",
        "title": "Coordinate generator paralleling PLC Modbus I/O & door instrument cutouts",
        "est_hrs": 6.0,
        "actual_hrs": 6.0,
        "next_arena": "Peer QC / Sr. Engineer",
        "status": DESIGNER_DAILY_LANES[0],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2602_WaterPlant_480V\03_Schematics",
        "file_name": "MCM-2602_PLC_Modbus_IO_Rev0.dwg",
        "working_note": "Waiting on customer EOR confirmation on generator Modbus register map.",
        "checkpoints": [
            {"label": "Door HMI & relay cutout dimensions verified", "done": False},
            {"label": "Generator Modbus RS-485 register table attached", "done": False},
        ],
        "sample_artifact": {
            "doc_type": "Generator Paralleling PLC & Door Cutout Layout",
            "revision": "Rev 0 (Awaiting EOR Register Map)",
            "summary": "PLC control rack wiring and front-door HMI/relay cutout alignment.",
            "rows": [
                {"Sheet": "E-301", "Title": "Paralleling PLC Digital Inputs/Outputs (Breaker 52a/52b)", "Status": "⏳ Queued"},
                {"Sheet": "E-302", "Title": "Modbus TCP/RTU Register Map to Cat/Cummins Gensets", "Status": "🚨 Blocked (EOR)"},
            ],
        },
    },
    {
        "task_id": "T-301",
        "req_id": "MCM-2603",
        "owner": "Victoire Mukose (Design Engineer)",
        "task_type": "3-Line & Protection Schematics",
        "title": "Place 4000A EUSERC utility CT compartment & metering blocks from Master Library",
        "est_hrs": 3.0,
        "actual_hrs": 3.0,
        "next_arena": "Peer QC / Sr. Engineer",
        "status": DESIGNER_DAILY_LANES[2],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2603_Solar_BESS_4000A\03_Schematics",
        "file_name": "MCM-2603_EUSERC_Metering_RevA.dwg",
        "working_note": "Used pre-built EUSERC 315/347 utility CT compartment assembly from Master Library—zero custom edits needed.",
        "checkpoints": [
            {"label": "EUSERC utility CT landing pads placed", "done": True},
            {"label": "Utility test-switch & potential fuse blocks wired", "done": True},
        ],
        "sample_artifact": {
            "doc_type": "4000A EUSERC Utility Metering Compartment Schematic",
            "revision": "Rev A — Passed Pre-Check",
            "summary": "Standardized EUSERC utility metering section built directly from Master Symbol Library.",
            "rows": [
                {"Section": "Utility Pull/CT", "Standard": "EUSERC Dwg 315 / 347 (4000A, 480V 3Ph 4W)", "Status": "✅ Verified"},
                {"Section": "Test Switch", "Standard": "10-Pole Meter Test Switch + Sealable Cover", "Status": "✅ Verified"},
            ],
        },
    },
    {
        "task_id": "T-302",
        "req_id": "MCM-2603",
        "owner": "Victoire Mukose (Design Engineer)",
        "task_type": "Mechanical Clearance & Layout",
        "title": "Draft front elevation & copper busbar phase detail",
        "est_hrs": 4.0,
        "actual_hrs": 4.0,
        "next_arena": "Mechanical / Sheet-Metal",
        "status": DESIGNER_DAILY_LANES[1],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2603_Solar_BESS_4000A\01_Elevations",
        "file_name": "MCM-2603_Front_Elevation_RevA.dwg",
        "working_note": "Front elevation and 4000A silver-plated busbar riser detail 85% complete; checking NEMA 3R pad anchor dimensions.",
        "checkpoints": [
            {"label": "Front elevation & breaker handle heights dimensioned", "done": True},
            {"label": "4000A copper busbar riser & neutral bar detailed", "done": True},
            {"label": "Base channel anchor bolt pattern verified", "done": False},
        ],
        "sample_artifact": {
            "doc_type": "4000A Switchboard Front Elevation & Busbar Riser (In Progress — 85%)",
            "revision": "Rev A (Working DWG)",
            "summary": "UL 891 front elevation and 4000A main busbar cross-section.",
            "rows": [
                {"View": "Front Elevation", "Dimensions": "90\" H x 108\" W x 36\" D (NEMA 3R)", "Status": "✅ Complete"},
                {"View": "Busbar Detail", "Dimensions": "4x (1/4\" x 6\") Copper per Phase, 100kAIC Braced", "Status": "🔄 Finalizing Anchors"},
            ],
        },
    },
    {
        "task_id": "T-303",
        "req_id": "MCM-2603",
        "owner": "Victoire Mukose (Design Engineer)",
        "task_type": "Peer QC & Interlock Verification",
        "title": "Run 12-point UL 891 self-check & package customer approval drawing",
        "est_hrs": 3.0,
        "actual_hrs": 3.0,
        "next_arena": "Customer Submittal Desk",
        "status": DESIGNER_DAILY_LANES[0],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2603_Solar_BESS_4000A\05_Submittals",
        "file_name": "MCM-2603_UL891_QC_Checklist.pdf",
        "working_note": "Ready to run 12-point UL 891 self-check right after T-302 finishes.",
        "checkpoints": [
            {"label": "12-point UL 891 & EUSERC self-check completed", "done": False},
            {"label": "Submittal PDF stamped for Customer Desk", "done": False},
        ],
        "sample_artifact": {
            "doc_type": "12-Point UL 891 Quality Gate Checklist",
            "revision": "Template v2.4",
            "summary": "Pre-submittal quality gate verifying wire bending space, busbar ampacity, and utility seal provisions.",
            "rows": [
                {"Gate Check": "NEC 312.6 Wire Bending Space", "Requirement": "Min 14 in for 600 kcmil parallel lugs", "Status": "⏳ Pending T-302"},
                {"Gate Check": "Master Library SKU Audit", "Requirement": "0 unlinked blocks in BOM export", "Status": "⏳ Pending T-302"},
            ],
        },
    },
    {
        "task_id": "T-401",
        "req_id": "MCM-2604",
        "owner": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "task_type": "Spec Intake & Symbol Triage",
        "title": "Audit 38kV relay spec & batch missing symbols to external library team",
        "est_hrs": 4.0,
        "actual_hrs": 4.0,
        "next_arena": "External Symbol Library Team",
        "status": DESIGNER_DAILY_LANES[0],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2604_Microgrid_38kV\00_Intake_Specs",
        "file_name": "MCM-2604_Symbol_Triage_Batch01.csv",
        "working_note": "Pre-sprint intake check to ensure all 38kV PT/CT & relay blocks are ready before Sprint 15.",
        "checkpoints": [
            {"label": "Customer 38kV spec cross-checked vs Master Library", "done": False},
            {"label": "Missing relay symbols batched with ERP SKUs", "done": False},
        ],
        "sample_artifact": {
            "doc_type": "Pre-Sprint Symbol Triage Batch (External Library SLA)",
            "revision": "Batch 01",
            "summary": "Deduplicated component list sent to the external symbol library team prior to drafting kickoff.",
            "rows": [
                {"Component": "38kV Cast-Resin Potential Transformer (350:1)", "Action": "New Symbol Ticket #LIB-884", "SLA Target": "48 Hrs"},
                {"Component": "LS ELECTRIC 38kV Vacuum Breaker Cubicle", "Action": "✅ Already in Master Library", "SLA Target": "Immediate"},
            ],
        },
    },
    {
        "task_id": "T-402",
        "req_id": "MCM-2604",
        "owner": "Ahmed Amin (Design Eng — LV/MV Power Systems)",
        "task_type": "Mechanical Clearance & Layout",
        "title": "Lock sheltered-aisle PDC skid footprint & shipping split locations",
        "est_hrs": 5.0,
        "actual_hrs": 5.0,
        "next_arena": "Mechanical / Sheet-Metal",
        "status": DESIGNER_DAILY_LANES[0],
        "folder_path": r"\\MCM-Vault\Projects\2026\MCM-2604_Microgrid_38kV\04_Mech_Layout",
        "file_name": "MCM-2604_PDC_Skid_Layout_Rev0.dwg",
        "working_note": "Coordinating 42-ft sheltered-aisle PDC structural base and highway shipping splits with Ignacio.",
        "checkpoints": [
            {"label": "PDC aisle width & breaker withdrawal clearance verified", "done": False},
            {"label": "Structural I-beam shipping split joints locked", "done": False},
        ],
        "sample_artifact": {
            "doc_type": "38kV Sheltered-Aisle PDC Structural Skid Footprint",
            "revision": "Rev 0 (Preliminary)",
            "summary": "Overall PDC building footprint and breaker withdrawal aisle dimensions.",
            "rows": [
                {"Zone": "38kV Lineup Aisle", "Dimension": "42'-0\" L x 14'-6\" W x 12'-0\" H", "Status": "⏳ Queued"},
                {"Zone": "Breaker Withdrawal Clearance", "Dimension": "78 in Clear Front Aisle", "Status": "⏳ Queued"},
            ],
        },
    },
]

DEFAULT_SPRINT_HISTORY = [
    {"sprint": "Sprint 11 (Baseline)", "planned_points": 30, "completed_points": 26, "business_value_delivered": 210},
    {"sprint": "Sprint 12 (Library Rollout)", "planned_points": 34, "completed_points": 32, "business_value_delivered": 268},
    {"sprint": "Sprint 13 (ERP Gate 1)", "planned_points": 38, "completed_points": 37, "business_value_delivered": 318},
    {"sprint": "Sprint 14 (Live Active)", "planned_points": 42, "completed_points": 36, "business_value_delivered": 337},
]

DEFAULT_HISTORICAL_TASK_LOGS = [
    {"sprint": "Sprint 12", "task_type": "ERP BOM & SKU Export", "engineer": "Ignacio Paz Biolley", "est_hrs": 4.0, "actual_hrs": 5.6},
    {"sprint": "Sprint 13", "task_type": "ERP BOM & SKU Export", "engineer": "Victoire Mukose", "est_hrs": 4.0, "actual_hrs": 5.4},
    {"sprint": "Sprint 12", "task_type": "3-Line & Protection Schematics", "engineer": "Ahmed Amin", "est_hrs": 6.0, "actual_hrs": 5.8},
    {"sprint": "Sprint 13", "task_type": "3-Line & Protection Schematics", "engineer": "Victoire Mukose", "est_hrs": 6.0, "actual_hrs": 6.7},
    {"sprint": "Sprint 12", "task_type": "Mechanical Clearance & Layout", "engineer": "Ignacio Paz Biolley", "est_hrs": 4.0, "actual_hrs": 3.8},
    {"sprint": "Sprint 13", "task_type": "Peer QC & Interlock Verification", "engineer": "Ahmed Amin", "est_hrs": 3.0, "actual_hrs": 2.8},
    {"sprint": "Sprint 13", "task_type": "Spec Intake & Symbol Triage", "engineer": "Victoire Mukose", "est_hrs": 3.5, "actual_hrs": 3.4},
]

DEFAULT_FRICTION_LOGS = [
    {
        "date": "Today",
        "engineer": "Ignacio Paz Biolley",
        "category": "External Symbol Library SLA",
        "issue": "Request LS ELECTRIC Susol 1600A ACB auxiliary contact schematic & 2D footprint block (Target SLA: 48 hrs)",
        "status": "Dispatched to External Library Team",
    },
    {
        "date": "Yesterday",
        "engineer": "Victoire Mukose",
        "category": "Sales Handoff",
        "issue": "Missing utility short-circuit available fault current (kAIC) on incoming quote packet",
        "status": "Sales Gate Added",
    },
]

def init_or_reset_demo_state(reset_to_hub: bool = False):
    st.session_state.erp_config = copy.deepcopy(DEFAULT_ERP_CONFIG)
    st.session_state.engineers = copy.deepcopy(DEFAULT_ENGINEERS)
    st.session_state.kudos_feed = copy.deepcopy(DEFAULT_KUDOS_FEED)
    st.session_state.backlog_items = copy.deepcopy(DEFAULT_BACKLOG_ITEMS)
    st.session_state.daily_tasks = copy.deepcopy(DEFAULT_DAILY_TASKS)
    st.session_state.sprint_history = copy.deepcopy(DEFAULT_SPRINT_HISTORY)
    st.session_state.historical_task_logs = copy.deepcopy(DEFAULT_HISTORICAL_TASK_LOGS)
    st.session_state.friction_logs = copy.deepcopy(DEFAULT_FRICTION_LOGS)
    st.session_state.erp_sync_history = []
    st.session_state.selected_req_id = "MCM-2601"
    st.session_state.selected_artifact_id = "T-103"
    st.session_state.demo_dirty = False
    if reset_to_hub:
        st.query_params["view"] = "hub"

if "base_app_url" not in st.session_state:
    st.session_state.base_app_url = "https://mcm-engineering-scrum.streamlit.app"

if "backlog_items" not in st.session_state or "kudos_feed" not in st.session_state:
    init_or_reset_demo_state(reset_to_hub=False)

# ---------------------------------------------------------
# QUERY PARAM ROUTING FOR QR CODES & DEEP ARTIFACT LINKS
# ---------------------------------------------------------
VIEW_OPTIONS = {
    "hub": "📱 Presentation QR Hub (Start Here)",
    "coo": "🏢 Byron Black (COO / Executive & Recognition)",
    "manager": "🧭 Wes Johnson (Engineering Manager & Rewards)",
    "engineer": "⚡ Design Engineer (Daily Tasks & Recognition)",
    "artifact": "📄 Live Project File / Drawing Preview (Demo Link)",
    "cross_team": "🤝 Cross-Team MCM Sync (Sales, Mech & Fab)",
    "rollout_90": "🗓️ First 90-Day 'No-Shock' Rollout Plan",
}

qp_view = st.query_params.get("view", "hub")
if qp_view not in VIEW_OPTIONS:
    qp_view = "hub"

qp_artifact = st.query_params.get("artifact", None)
if qp_artifact and any(t["task_id"] == qp_artifact for t in st.session_state.daily_tasks):
    st.session_state.selected_artifact_id = qp_artifact

# ---------------------------------------------------------
# SIDEBAR NAVIGATION, RESET CONTROL & LIVE URL CONFIG
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚡ MCM Engineering × LS ELECTRIC")
    st.caption("Hardware-Adapted Scrum & ERP Execution Prototype")

    selected_key = st.radio(
        "Switch Perspective:",
        options=list(VIEW_OPTIONS.keys()),
        format_func=lambda k: VIEW_OPTIONS[k],
        index=list(VIEW_OPTIONS.keys()).index(qp_view),
    )
    if selected_key != qp_view:
        st.query_params["view"] = selected_key

    st.divider()
    st.markdown("**🧪 Demo Sandbox Control**")
    if st.session_state.get("demo_dirty", False):
        st.warning("Sandbox modified during testing.")
    else:
        st.success("Demo is in clean default state.")

    if st.button("↺ Reset Demo to Default State", use_container_width=True, type="secondary"):
        init_or_reset_demo_state(reset_to_hub=True)
        st.toast("Demo reset to clean starting state!")
        st.rerun()

    st.divider()
    st.markdown("**🔗 Live QR Base URL**")
    st.session_state.base_app_url = st.text_input(
        "Deployed App URL (updates all QR codes live):",
        value=st.session_state.base_app_url,
        label_visibility="collapsed",
    )
    st.caption("Scan any QR code on screen with your phone to jump straight into that role view.")

# ---------------------------------------------------------
# TOP BANNER
# ---------------------------------------------------------
st.markdown(f"""
<div class="hero-banner">
    <h2>MCM Engineering II / LS ELECTRIC Utah — Switchgear Scrum & ERP Bridge</h2>
    <p>Active View: <strong>{VIEW_OPTIONS[selected_key]}</strong> &nbsp;|&nbsp; Enoch, UT Manufacturing Expansion Prototype</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# VIEW 1: PRESENTATION QR HUB (FOR BYRON & WES TO SCAN)
# =========================================================
if selected_key == "hub":
    render_view_guide(
        title="How to Navigate This Interactive Prototype",
        purpose="Connects MCM's external symbol library workflow, Design Engineering daily tasks, zero-surveillance file visibility, AI decision analytics, and people-first recognition.",
        steps=[
            ("Step 1 — Scan", "Point a phone camera at the Master QR Code on the left (or any Role QR Code on the right) to launch that perspective on mobile."),
            ("Step 2 — Test Recognition & Workflows", "Complete tasks, send peer kudos, or endorse COO Spot Awards across Ahmed, Ignacio, and Victoire to see how the system celebrates engineering craftsmanship."),
            ("Step 3 — Reset Anytime", "Click 'Reset Demo to Default State' in the left sidebar to restore all baseline projects, tasks, and recognition points."),
        ],
    )

    col_master, col_roles = st.columns([1.1, 2.2], gap="large")

    with col_master:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("#### 🎯 Master Presentation QR")
        st.markdown("Scan once on your phone to test all perspectives live during lunch:")
        hub_url = f"{st.session_state.base_app_url.rstrip('/')}/?view=hub"
        st.image(make_qr_bytes(hub_url), width=230)
        st.code(hub_url, language="text")
        st.markdown(
            "**People-First Design:** Built to recognize craftsmanship, peer teamwork, and reliability—giving designers real rewards and leadership clear visibility without micromanagement."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_roles:
        r1, r2 = st.columns(2)
        role_cards = [
            ("coo", "🏢 Byron Black (COO / Executive)", "View Live Workbench Pulse, approve COO Spot Awards, inspect AI Sprint Telemetry, and test Oracle ERP staging."),
            ("manager", "🧭 Wes Johnson (Eng. Manager)", "Visual MCM Arena board, award recognition & kudos, inspect task-type cycle times, and coach engineer growth."),
            ("engineer", "⚡ Design Engineer (Daily Tasks)", "Pull daily tasks, share working file links & checkpoints, earn Impact Points & badges, and send peer shoutouts."),
            ("artifact", "📄 Live File / Artifact Preview", "Jump directly into sample switchgear 3-line schematics, ERP eBOMs, and mechanical clearance sheets linked from task cards."),
        ]
        for idx, (r_key, r_title, r_desc) in enumerate(role_cards):
            target_col = r1 if idx % 2 == 0 else r2
            with target_col:
                st.markdown('<div class="role-card">', unsafe_allow_html=True)
                st.markdown(f"**{r_title}**")
                st.markdown(r_desc)
                role_url = f"{st.session_state.base_app_url.rstrip('/')}/?view={r_key}"
                c_qr, c_btn = st.columns([1, 1.2])
                with c_qr:
                    st.image(make_qr_bytes(role_url), width=115)
                with c_btn:
                    st.write("")
                    if st.button("Open View →", key=f"jump_{r_key}", use_container_width=True):
                        st.query_params["view"] = r_key
                        st.rerun()
                    st.code(f"?view={r_key}", language="text")
                st.markdown("</div>", unsafe_allow_html=True)
                st.write("")

# =========================================================
# VIEW 2: BYRON BLACK (COO / EXECUTIVE & RECOGNITION)
# =========================================================
elif selected_key == "coo":
    render_view_guide(
        title="Executive Throughput, People Recognition & ERP Bridge (COO View)",
        purpose="Connects operational throughput with people-first recognition—allowing executive leadership to spot great craftsmanship, approve spot awards, and track AI telemetry.",
        steps=[
            ("Step 1 — People & Spot Awards", "Use Tab 1 to see Impact Points and badges for Ahmed, Ignacio, and Victoire, and endorse peer shoutouts with a +50 pt COO Spot Bonus."),
            ("Step 2 — Live Workbench & ERP Staging", "Use Tabs 2 & 3 to inspect active CAD/BOM files without micromanagement and test validated eBOM-to-ERP staging."),
            ("Step 3 — AI Telemetry & Arena Board", "Use Tabs 4 & 5 to click the ❓ guides on Velocity & Business Value, read AI's combined recommendation, and inspect the 6-stage MCM Arena board."),
        ],
    )

    render_video_guide("🎬 Watch Quick Video Guide: COO Executive & ERP Bridge Workflow", "coo_walkthrough.mp4")

    open_blockers = sum(1 for i in st.session_state.backlog_items if i["blocker"].strip())
    synced_count = sum(1 for i in st.session_state.backlog_items if i["erp_synced"])
    total_kudos = sum(e.get("kudos_pts", 0) for e in st.session_state.engineers)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Team Impact Points Earned", f"{total_kudos} pts", "3 Engineers Recognized")
    m2.metric("First-Pass Peer QC Rate", "91%", "-38% Shop-Floor RFIs")
    m3.metric("ERP BOM Gate Synced", f"{synced_count} / {len(st.session_state.backlog_items)}", "Auto-Extracted from Library")
    m4.metric("External Library Impact", "~1,150 Eng Hrs Saved", f"{open_blockers} Open Blocker(s)")

    st.divider()
    tab_kudos, tab_pulse, tab_erp, tab_stats, tab_board = st.tabs([
        "🏆 1. People & Spot Awards",
        "👀 2. Live Designer Workbench Pulse",
        "🔌 3. Live ERP Bridge & Library Gate",
        "🤖 4. Sprint Telemetry & AI Advisor",
        "🗂️ 5. Live Visual MCM Arena Board",
    ])

    with tab_kudos:
        render_recognition_and_rewards_panel(role_mode="coo", current_sender="Byron Black (COO)")

    with tab_pulse:
        render_active_workbench_snapshot(viewer_key="coo_wb")

    with tab_erp:
        st.markdown("#### External Symbol Library → ERP Staging Handshake")
        st.write(
            "Ensures every component built by MCM's external symbol library team carries a verified ERP SKU and footprint "
            "before entering schematic drafting—preventing duplicate vendor requests and manual BOM re-typing."
        )
        c_cfg, c_sim = st.columns([1, 1.3], gap="large")
        with c_cfg:
            st.session_state.erp_config["system"] = st.selectbox(
                "Target MCM / LS ELECTRIC ERP Platform:",
                [
                    "Oracle ERP / NetSuite (MCM Standard)",
                    "SAP S/4HANA (LS ELECTRIC Global)",
                    "Epicor Kinetic (ETO Switchgear)",
                    "Sage 100 / MAS 200",
                ],
                index=0,
            )
            st.session_state.erp_config["endpoint_url"] = st.text_input(
                "Special ERP Webhook / Staging URL:",
                value=st.session_state.erp_config["endpoint_url"],
            )
            st.session_state.erp_config["enforce_master_library"] = st.checkbox(
                "Gate 1A: Require verified Master Library blocks (block unlinked ad-hoc symbols)",
                value=st.session_state.erp_config["enforce_master_library"],
            )
            st.session_state.erp_config["auto_gate_check"] = st.checkbox(
                "Gate 1B: Require Peer QC & ERP SKU match before mBOM release",
                value=st.session_state.erp_config["auto_gate_check"],
            )
            selected_job_id = st.selectbox(
                "Select Switchgear Lineup to Test ERP Sync:",
                [item["id"] + " — " + item["title"] for item in st.session_state.backlog_items],
            )
            job_obj = next(i for i in st.session_state.backlog_items if i["id"] == selected_job_id.split(" — ")[0])

            if st.button("🚀 Simulate ERP Staging Sync", type="primary", use_container_width=True):
                job_obj["erp_synced"] = True
                job_obj["library_compliant"] = True
                st.session_state.demo_dirty = True
                st.session_state.erp_sync_history.insert(0, {
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "job_id": job_obj["id"],
                    "erp": st.session_state.erp_config["system"],
                    "status": "200 OK — Library eBOM → Validated mBOM Staged",
                })
                st.success(f"Validated & staged {job_obj['id']} payload to `{st.session_state.erp_config['endpoint_url']}`.")

            if st.session_state.erp_sync_history:
                st.markdown("**Recent Test Sync Log:**")
                st.dataframe(pd.DataFrame(st.session_state.erp_sync_history), use_container_width=True, hide_index=True)

        with c_sim:
            done_t, total_t = get_req_task_stats(job_obj["id"])
            payload = {
                "erp_target": st.session_state.erp_config["system"],
                "timestamp_utc": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                "project_id": job_obj["id"],
                "customer_segment": job_obj["customer"],
                "business_value_score": job_obj["business_value"],
                "mcm_arena_stage": job_obj["stage"],
                "daily_tasks_completed": f"{done_t}/{total_t}",
                "master_symbol_library_verified": job_obj.get("library_compliant", True),
                "external_library_sla": "ACTIVE_48HR_TURNAROUND",
                "bom_extraction_source": "ECAD_Master_Library_AutoBOM",
                "long_lead_bom_released": job_obj["erp_synced"],
                "standards_gate": ["UL_891", "ANSI_C37_20_2", "NEC_408"],
                "assigned_lead": job_obj["owner"],
                "open_impediments": job_obj["blocker"] or "NONE",
            }
            st.markdown("**Structured ERP / BI Payload Preview (JSON):**")
            st.json(payload)

    with tab_stats:
        render_telemetry_and_ai_panel(panel_key="coo_stats")

    with tab_board:
        st.markdown("#### Executive Visual Snapshot — All Active Switchgear Lineups Across MCM Arenas")
        render_visual_arena_board(board_key="coo_board")

# =========================================================
# VIEW 3: WES JOHNSON (ENGINEERING MANAGER & REWARDS)
# =========================================================
elif selected_key == "manager":
    render_view_guide(
        title="Engineering Manager Command Center (Workbench Pulse, Recognition & AI Stats)",
        purpose="Balances clear operational visibility with active recognition—so engineers know their craftsmanship, peer help, and clean handoffs are noticed and rewarded.",
        steps=[
            ("Step 1 — Workbench Pulse & MCM Arena Board", "Use Tab 1 to monitor active files, checkpoints, and the 6-stage MCM Arena board across Ahmed, Ignacio, and Victoire."),
            ("Step 2 — Recognize & Reward Great Work", "Use Tab 2 to award Impact Points, badges, and reward tiers for zero-redline Peer QC, on-time BOMs, and peer mentoring."),
            ("Step 3 — AI Telemetry, Assignments & Coaching", "Use Tabs 3–7 to click the ❓ guides on Velocity & Business Value, review AI's combined recommendations, assign Business Value, and manage the external library SLA."),
        ],
    )

    render_video_guide("🎬 Watch Quick Video Guide: Engineering Manager Daily & Sprint Workflow", "manager_walkthrough.mp4")

    t_board, t_kudos, t_stats, t_assign, t_new, t_skills, t_tools = st.tabs([
        "🗂️ 1. Workbench & Arena Board",
        "🏆 2. Recognize & Reward Team",
        "🤖 3. Sprint Stats & AI Advisor",
        "🎯 4. Assign Value & Fit",
        "➕ 5. Add Requirement & Tasks",
        "📈 6. Competency & Coaching",
        "🛠️ 7. External Library SLA",
    ])

    with t_board:
        render_active_workbench_snapshot(viewer_key="mgr_wb")
        st.divider()
        f_col1, f_col2 = st.columns([1.2, 2.5])
        with f_col1:
            designer_filter = st.selectbox(
                "Filter Visual Board by Design Engineer:",
                ["All Designers"] + [e["name"] for e in st.session_state.engineers] + ["Unassigned (Backlog)"],
                key="mgr_designer_filter",
            )
        with f_col2:
            st.write("")
            st.caption("Each card shows the assigned designer, completed daily tasks count, Story Points, Business Value, and live Blocker status.")
        render_visual_arena_board(board_key="mgr_board", filter_owner=designer_filter)

    with t_kudos:
        render_recognition_and_rewards_panel(role_mode="manager", current_sender="Wes Johnson (Eng. Manager)")

    with t_stats:
        render_telemetry_and_ai_panel(panel_key="mgr_stats")

    with t_assign:
        st.markdown("#### Assign Priority, Business Value & Best-Fit Engineer")
        job_titles = [f"{i['id']}: {i['title']}" for i in st.session_state.backlog_items]
        chosen_idx = st.selectbox("Select Requirement Card:", range(len(job_titles)), format_func=lambda x: job_titles[x])
        item = st.session_state.backlog_items[chosen_idx]

        c1, c2, c3 = st.columns(3)
        with c1:
            new_bv = st.slider("Business Value Score (Margin / Deadline Urgency)", 10, 100, item["business_value"])
        with c2:
            new_pts = st.select_slider("Hardware Complexity (Story Points)", options=[1, 2, 3, 5, 8, 13], value=item["story_points"])
        with c3:
            eng_names = ["Unassigned (Backlog)"] + [e["name"] for e in st.session_state.engineers]
            curr_owner_idx = eng_names.index(item["owner"]) if item["owner"] in eng_names else 0
            new_owner = st.selectbox("Assign / Pair Engineer:", eng_names, index=curr_owner_idx)

        st.info(
            "**Smart Fit Recommendation:**\n"
            "- **LV/MV Power Systems & Relaying:** *Ahmed Amin* (5/5 LV/MV Power Systems & Protective Relaying)\n"
            "- **Enclosure, Busbar & Sheet-Metal Layout:** *Ignacio Paz Biolley* (5/5 Mech / Enclosure Layout)\n"
            "- **Master CAD Library & UL 891 / EUSERC:** *Victoire Mukose* (5/5 Master CAD Library)"
        )

        if st.button("💾 Update Sprint Priority & Assignment", type="primary"):
            st.session_state.backlog_items[chosen_idx]["business_value"] = new_bv
            st.session_state.backlog_items[chosen_idx]["story_points"] = new_pts
            st.session_state.backlog_items[chosen_idx]["owner"] = new_owner
            for t in st.session_state.daily_tasks:
                if t["req_id"] == item["id"] and t["status"] != DESIGNER_DAILY_LANES[2]:
                    t["owner"] = new_owner
            st.session_state.demo_dirty = True
            st.success(f"Updated {item['id']} → Value: {new_bv}, Points: {new_pts}, Owner: {new_owner}")

    with t_new:
        st.markdown("#### Create a New Switchgear Requirement + Achievable Daily Tasks")
        with st.form("new_job_form"):
            nc1, nc2 = st.columns(2)
            n_id = nc1.text_input("Job ID", value=f"MCM-260{len(st.session_state.backlog_items) + 1}")
            n_cust = nc2.text_input("Customer / Segment", value="Tier-1 Hyperscale Data Center")
            n_title = st.text_input("Switchgear Lineup Description", value="2000A Low-Voltage Drawout Switchboard (UL 891)")
            nc3, nc4, nc5 = st.columns(3)
            n_bv = nc3.slider("Business Value", 10, 100, 88)
            n_pts = nc4.selectbox("Story Points", [1, 2, 3, 5, 8, 13], index=3)
            n_owner = nc5.selectbox("Assign Engineer", [e["name"] for e in st.session_state.engineers])
            tc1, tc2 = st.columns([2, 1])
            n_task1 = tc1.text_input("Daily Task 1 (Ready to Pull)", value="Export long-lead 2000A drawout breaker BOM to Oracle ERP")
            n_type1 = tc2.selectbox("Task 1 Category", TASK_CATEGORIES, index=1)
            tc3, tc4 = st.columns([2, 1])
            n_task2 = tc3.text_input("Daily Task 2 (Ready to Pull)", value="Draft 1-line & 3-line protection schematics using Master Library")
            n_type2 = tc4.selectbox("Task 2 Category", TASK_CATEGORIES, index=0)
            submitted = st.form_submit_button("➕ Add Requirement & Daily Tasks", type="primary")
            if submitted and n_title.strip():
                clean_id = n_id.strip()
                st.session_state.backlog_items.append({
                    "id": clean_id,
                    "title": n_title.strip(),
                    "customer": n_cust.strip(),
                    "business_value": n_bv,
                    "story_points": n_pts,
                    "est_hours": n_pts * 3,
                    "owner": n_owner,
                    "stage": MCM_ARENA_STAGES[0],
                    "erp_synced": False,
                    "library_compliant": True,
                    "blocker": "",
                    "smart": {
                        "S": f"Complete {n_title.strip()} schematics and eBOM using Master Symbol Library.",
                        "M": "All daily tasks completed & verified through Peer QC.",
                        "A": f"{n_pts} pts scoped within sprint capacity.",
                        "R": "Supports Enoch Q2 fabrication schedule.",
                        "T": "End of Current Sprint",
                    },
                })
                if n_task1.strip():
                    t1_id = f"T-{len(st.session_state.daily_tasks) + 501}"
                    st.session_state.daily_tasks.append({
                        "task_id": t1_id,
                        "req_id": clean_id,
                        "owner": n_owner,
                        "task_type": n_type1,
                        "title": n_task1.strip(),
                        "est_hrs": 4.0,
                        "actual_hrs": 4.0,
                        "next_arena": "Purchasing / Oracle ERP",
                        "status": DESIGNER_DAILY_LANES[0],
                        "folder_path": rf"\\MCM-Vault\Projects\2026\{clean_id}\02_ERP_BOM",
                        "file_name": f"{clean_id}_Breaker_eBOM_Rev0.xlsx",
                        "working_note": "Ready to pull and verify Master Library SKUs.",
                        "checkpoints": [
                            {"label": "Verify breaker SKUs in Master Library", "done": False},
                            {"label": "Stage eBOM to Oracle ERP Gate 1", "done": False},
                        ],
                        "sample_artifact": {
                            "doc_type": f"{clean_id} Engineering BOM (eBOM)",
                            "revision": "Rev 0 (Template)",
                            "summary": "Generated from Master Symbol Library attributes.",
                            "rows": [{"Item": "1", "Part Number": "LS-ACB-2000A", "Description": "2000A Drawout Breaker", "Status": "⏳ Pending"}],
                        },
                    })
                if n_task2.strip():
                    t2_id = f"T-{len(st.session_state.daily_tasks) + 502}"
                    st.session_state.daily_tasks.append({
                        "task_id": t2_id,
                        "req_id": clean_id,
                        "owner": n_owner,
                        "task_type": n_type2,
                        "title": n_task2.strip(),
                        "est_hrs": 5.0,
                        "actual_hrs": 5.0,
                        "next_arena": "Peer QC / Sr. Engineer",
                        "status": DESIGNER_DAILY_LANES[0],
                        "folder_path": rf"\\MCM-Vault\Projects\2026\{clean_id}\03_Schematics",
                        "file_name": f"{clean_id}_3Line_Rev0.dwg",
                        "working_note": "Ready to pull into Today's Focus.",
                        "checkpoints": [
                            {"label": "Place Master Library 1-line & 3-line blocks", "done": False},
                            {"label": "Run Peer QC check before submittal", "done": False},
                        ],
                        "sample_artifact": {
                            "doc_type": f"{clean_id} 1-Line & 3-Line Schematics",
                            "revision": "Rev 0 (Template)",
                            "summary": "Drafted using standardized Master Symbol Library blocks.",
                            "rows": [{"Sheet": "E-101", "Title": "Main Switchboard 3-Line Diagram", "Status": "⏳ Pending"}],
                        },
                    })
                st.session_state.demo_dirty = True
                st.success(f"Added {clean_id} and its daily tasks! Check the Design Engineer view to pull them.")

    with t_skills:
        st.markdown("#### Switchgear Engineering Competency Heatmap & Growth Roadmap")
        skill_rows = []
        for e in st.session_state.engineers:
            row = {
                "Engineer": e["name"],
                "Impact Pts": f"🏆 {e.get('kudos_pts', 0)}",
                "First-Pass QC": e.get("first_pass_qc", "92%"),
                "Avg Velocity": f"{e['velocity_avg']} pts",
                "Load": f"{e['assigned_hrs']}/{e['capacity_hrs']} hrs",
            }
            row.update(e["skills"])
            skill_rows.append(row)
        st.dataframe(pd.DataFrame(skill_rows), use_container_width=True, hide_index=True)

        st.markdown("#### Individualized Coaching & Environment Enablement")
        for idx, e in enumerate(st.session_state.engineers):
            with st.expander(f"👤 {e['name']} — Targeted Training & Tool Enablement", expanded=True):
                new_gp = st.text_input("Skill Growth Plan:", value=e["growth_plan"], key=f"gp_{idx}")
                new_tn = st.text_input("Environment / Tool Upgrade:", value=e["tool_need"], key=f"tn_{idx}")
                if new_gp != e["growth_plan"] or new_tn != e["tool_need"]:
                    st.session_state.engineers[idx]["growth_plan"] = new_gp
                    st.session_state.engineers[idx]["tool_need"] = new_tn
                    st.session_state.demo_dirty = True

    with t_tools:
        st.markdown("#### External Symbol Library SLA Queue & Engineer Tool Requests")
        st.caption("All symbol requests are deduplicated and paired with ERP SKUs before dispatching to the external library team.")
        st.dataframe(pd.DataFrame(st.session_state.friction_logs), use_container_width=True, hide_index=True)

# =========================================================
# VIEW 4: DESIGN ENGINEER (DAILY TASKS + RECOGNITION & REWARDS)
# =========================================================
elif selected_key == "engineer":
    render_view_guide(
        title="Design Engineer Daily Workspace (Daily Tasks, File Visibility & Recognition)",
        purpose="Makes daily engineering progress effortless to share while automatically crediting Impact Points, craftsmanship badges, and peer shoutouts for great work.",
        steps=[
            ("Step 1 — Check In & See Your Recognition Card", "Tap your name below (Ahmed, Ignacio, or Victoire) to see your Impact Points, earned badges, reward tier progress, and active Requirement Cards."),
            ("Step 2 — Pull Daily Task, Update File/Checkpoints & Earn Points", "Pull a task into 'Today's Focus', update your working file or sub-checkpoints, and click '✅ Done (+25 Pts)' to earn Impact Points automatically."),
            ("Step 3 — Send a Peer Shoutout", "Scroll down anytime to recognize a teammate who helped unblock a drawing, symbol, or Peer QC check."),
        ],
    )

    render_video_guide("🎬 Watch Quick Video Guide: How to Use the Design Engineer View", "engineer_walkthrough.mp4")

    c_login, c_qr = st.columns([2.4, 0.8])
    with c_login:
        active_eng = st.selectbox(
            "Step 1A — Quick QR Standup Check-In (Tap Your Name):",
            [e["name"] for e in st.session_state.engineers],
        )
        eng_idx = next(idx for idx, e in enumerate(st.session_state.engineers) if e["name"] == active_eng)
        eng_profile = st.session_state.engineers[eng_idx]
        my_reqs = [i for i in st.session_state.backlog_items if i["owner"] == active_eng]
        if not my_reqs:
            my_reqs = st.session_state.backlog_items
        st.progress(
            eng_profile["assigned_hrs"] / eng_profile["capacity_hrs"],
            text=f"Sprint Capacity: {eng_profile['assigned_hrs']} / {eng_profile['capacity_hrs']} hrs allocated • 🏆 {eng_profile.get('kudos_pts', 0)} Impact Points",
        )
    with c_qr:
        st.caption("Standup QR (`?view=engineer`)")
        st.image(make_qr_bytes(f"{st.session_state.base_app_url.rstrip('/')}/?view=engineer"), width=105)

    my_pts = eng_profile.get("kudos_pts", 0)
    next_goal = 250 if my_pts < 250 else 500
    reward_name = "4 Hours Paid Flex / Early-Friday PTO" if my_pts < 250 else "$250 Quarterly Craftsmanship Spot Bonus"
    badges_str = "".join(f'<span class="badge-pill">{b}</span>' for b in eng_profile.get("badges", []))
    st.markdown(f"""
    <div class="kudos-banner">
        <div style="display:flex; justify-content:space-between; flex-wrap:wrap; align-items:center;">
            <div>
                <strong>🏆 Your Craftsmanship & Recognition Card ({active_eng.split(' (')[0]}):</strong> &nbsp;
                <span><strong>{my_pts} Impact Pts</strong> ({next_goal - my_pts} pts away from <em>{reward_name}</em>)</span>
            </div>
            <div>{badges_str}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # TIER 1: PRODUCT OWNER / SWITCHGEAR REQUIREMENT CARDS
    st.markdown("#### Step 1B — Select an Active Switchgear Requirement Card (Product Owner Deliverable)")
    st.caption("Click a Requirement Card below to inspect its SMART goal and work on its broken-down daily tasks:")

    if st.session_state.get("selected_req_id") not in [r["id"] for r in my_reqs]:
        st.session_state.selected_req_id = my_reqs[0]["id"]

    req_cols = st.columns(len(my_reqs))
    for idx, req in enumerate(my_reqs):
        done_cnt, total_cnt = get_req_task_stats(req["id"])
        is_selected = (req["id"] == st.session_state.selected_req_id)
        card_class = "req-card req-card-selected" if is_selected else "req-card"
        with req_cols[idx]:
            st.markdown(f"""
            <div class="{card_class}">
                <div class="req-card-sub"><strong>{req['id']}</strong> • {req['stage']}</div>
                <div class="req-card-title">{req['title']}</div>
                <div class="req-card-sub">Customer: {req['customer']}</div>
                <div class="req-card-sub" style="margin-top:4px;"><strong>Daily Tasks Complete:</strong> {done_cnt} of {total_cnt}</div>
            </div>
            """, unsafe_allow_html=True)
            st.progress(done_cnt / max(total_cnt, 1))
            btn_label = "✅ Active Requirement (Viewing Tasks)" if is_selected else f"📂 Open {req['id']} Tasks"
            if st.button(btn_label, key=f"sel_req_{req['id']}", use_container_width=True, type="primary" if is_selected else "secondary"):
                st.session_state.selected_req_id = req["id"]
                st.rerun()

    active_req = next(r for r in my_reqs if r["id"] == st.session_state.selected_req_id)
    active_req_idx = next(idx for idx, r in enumerate(st.session_state.backlog_items) if r["id"] == active_req["id"])
    done_cnt, total_cnt = get_req_task_stats(active_req["id"])

    with st.expander(f"📋 SMART Deliverable Criteria for {active_req['id']} — {active_req['title']}", expanded=False):
        s = active_req["smart"]
        st.markdown(f"""
        <div class="smart-box">
            <div><strong>S (Specific):</strong> {s['S']}</div>
            <div><strong>M (Measurable):</strong> {s['M']}</div>
            <div><strong>A (Achievable):</strong> {s['A']}</div>
            <div><strong>R (Relevant):</strong> {s['R']}</div>
            <div><strong>T (Time-Bound):</strong> {s['T']}</div>
        </div>
        """, unsafe_allow_html=True)

    if total_cnt > 0 and done_cnt == total_cnt:
        curr_stage_i = MCM_ARENA_STAGES.index(active_req["stage"])
        if curr_stage_i < len(MCM_ARENA_STAGES) - 1:
            next_arena_name = MCM_ARENA_STAGES[curr_stage_i + 1]
            st.success(f"🎉 All {total_cnt} daily tasks for **{active_req['id']}** are complete! Ready to pass to **{next_arena_name}**.")
            if st.button(f"🚀 Release {active_req['id']} Package → {next_arena_name} (+50 Bonus Pts)", type="primary", use_container_width=True):
                st.session_state.backlog_items[active_req_idx]["stage"] = next_arena_name
                st.session_state.engineers[eng_idx]["kudos_pts"] = st.session_state.engineers[eng_idx].get("kudos_pts", 0) + 50
                st.session_state.demo_dirty = True
                st.toast(f"Released {active_req['id']} to {next_arena_name} & earned +50 Impact Pts!")
                st.rerun()
        else:
            st.success(f"✅ **{active_req['id']}** has already been released to **{active_req['stage']}**!")

    st.divider()

    # TIER 2: 3-COLUMN DAILY ACHIEVABLE TASK BOARD WITH FILE/FOLDER & CHECKPOINTS
    st.markdown(f"#### Step 2 — Achievable Daily Tasks for `{active_req['id']}` (Pull → Update File/Checkpoints → Earn +25 Pts on Handoff)")

    req_tasks = [t for t in st.session_state.daily_tasks if t["req_id"] == active_req["id"]]

    lane_cols = st.columns(3, gap="medium")
    for l_idx, lane_name in enumerate(DESIGNER_DAILY_LANES):
        lane_tasks = [t for t in req_tasks if t["status"] == lane_name]
        with lane_cols[l_idx]:
            st.markdown(
                f'<div class="kanban-col-header">{lane_name}<br><small>({len(lane_tasks)} task(s))</small></div>',
                unsafe_allow_html=True,
            )
            if not lane_tasks:
                st.caption("— No tasks in this column —")
            for task in lane_tasks:
                real_t_idx = next(idx for idx, x in enumerate(st.session_state.daily_tasks) if x["task_id"] == task["task_id"])
                c_cls = "kanban-card kanban-card-focus" if l_idx == 1 else ("kanban-card kanban-card-done" if l_idx == 2 else "kanban-card")
                h_cls = "handoff-chip handoff-chip-done" if l_idx == 2 else "handoff-chip"
                h_prefix = "✅ Passed → " if l_idx == 2 else "Next MCM Team → "
                time_label = (
                    f"Est: {task['est_hrs']}h | Actual: {task.get('actual_hrs', task['est_hrs'])}h • +25 Pts Earned"
                    if l_idx == 2
                    else f"Est: ~{task['est_hrs']} hrs • +25 Impact Pts"
                )
                st.markdown(f"""
                <div class="{c_cls}">
                    <div class="kanban-card-meta"><strong>{task['task_id']}</strong> • {task['task_type']}<br>{time_label}</div>
                    <div class="kanban-card-title">{task['title']}</div>
                    <div class="file-path-box">📂 {task.get('folder_path', '')}<br>📄 <strong>{task.get('file_name', '')}</strong></div>
                    <div class="{h_cls}">{h_prefix}{task['next_arena']}</div>
                </div>
                """, unsafe_allow_html=True)

                if st.button(f"🔗 Open Demo File ({task.get('file_name', 'Preview')})", key=f"art_btn_{task['task_id']}", use_container_width=True):
                    st.session_state.selected_artifact_id = task["task_id"]
                    st.query_params["view"] = "artifact"
                    st.query_params["artifact"] = task["task_id"]
                    st.rerun()

                if l_idx == 0:
                    if st.button("▶ Pull into Today's Focus", key=f"pull_{task['task_id']}", use_container_width=True, type="primary"):
                        st.session_state.daily_tasks[real_t_idx]["status"] = DESIGNER_DAILY_LANES[1]
                        st.session_state.demo_dirty = True
                        st.toast(f"Pulled {task['task_id']} into Today's Focus!")
                        st.rerun()
                elif l_idx == 1:
                    with st.expander("📂 Share Working File, Checkpoints & 1-Line Pulse", expanded=True):
                        checks = task.get("checkpoints", [])
                        for c_i, chk in enumerate(checks):
                            new_val = st.checkbox(chk["label"], value=chk["done"], key=f"chk_{task['task_id']}_{c_i}")
                            if new_val != chk["done"]:
                                st.session_state.daily_tasks[real_t_idx]["checkpoints"][c_i]["done"] = new_val
                                st.session_state.demo_dirty = True
                                st.rerun()

                        new_fname = st.text_input(
                            "Active File / Revision Name:",
                            value=task.get("file_name", ""),
                            key=f"fn_{task['task_id']}",
                        )
                        new_note = st.text_input(
                            "1-Line Status Pulse (visible to Manager/COO):",
                            value=task.get("working_note", ""),
                            key=f"wn_{task['task_id']}",
                        )
                        if new_fname != task.get("file_name", "") or new_note != task.get("working_note", ""):
                            st.session_state.daily_tasks[real_t_idx]["file_name"] = new_fname
                            st.session_state.daily_tasks[real_t_idx]["working_note"] = new_note
                            st.session_state.demo_dirty = True

                    logged_hrs = st.number_input(
                        "Actual Hours Spent (feeds AI cycle-time stats):",
                        min_value=0.5,
                        max_value=24.0,
                        value=float(task.get("actual_hrs", task["est_hrs"])),
                        step=0.5,
                        key=f"hrs_{task['task_id']}",
                    )
                    b_left, b_right = st.columns(2)
                    if b_left.button("◀ Back", key=f"unpull_{task['task_id']}", use_container_width=True):
                        st.session_state.daily_tasks[real_t_idx]["status"] = DESIGNER_DAILY_LANES[0]
                        st.session_state.demo_dirty = True
                        st.rerun()
                    if b_right.button("✅ Done (+25 Pts)", key=f"done_{task['task_id']}", use_container_width=True, type="primary"):
                        for c_item in st.session_state.daily_tasks[real_t_idx].get("checkpoints", []):
                            c_item["done"] = True
                        st.session_state.daily_tasks[real_t_idx]["actual_hrs"] = logged_hrs
                        st.session_state.daily_tasks[real_t_idx]["status"] = DESIGNER_DAILY_LANES[2]
                        st.session_state.engineers[eng_idx]["kudos_pts"] = st.session_state.engineers[eng_idx].get("kudos_pts", 0) + 25
                        st.session_state.demo_dirty = True
                        st.toast(f"Earned +25 Impact Pts & passed {task['task_id']} to {task['next_arena']}!")
                        st.rerun()
                elif l_idx == 2:
                    if st.button("↩ Reopen Task", key=f"reopen_{task['task_id']}", use_container_width=True):
                        st.session_state.daily_tasks[real_t_idx]["status"] = DESIGNER_DAILY_LANES[1]
                        st.session_state.demo_dirty = True
                        st.rerun()

    st.divider()
    render_recognition_and_rewards_panel(role_mode="engineer", current_sender=active_eng)

    st.divider()
    c_blk, c_sym = st.columns(2, gap="large")
    with c_blk:
        st.markdown("#### Step 3A — Flag or Clear a Blocker / RFI on Active Requirement")
        curr_blk = active_req["blocker"]
        new_blk = st.text_input(
            f"Blocker / RFI for {active_req['id']} (leave blank to mark On Track):",
            value=curr_blk,
            placeholder="e.g., Waiting on utility CT ratio approval",
        )
        if st.button("🚨 Save Blocker Status", use_container_width=True):
            st.session_state.backlog_items[active_req_idx]["blocker"] = new_blk.strip()
            st.session_state.demo_dirty = True
            st.toast("Updated blocker status on visual board!")
            st.rerun()

    with c_sym:
        st.markdown("#### Step 3B — Request Symbol from External Symbol Library Team")
        f_cat = st.selectbox("Category:", ["External Symbol Library SLA", "ERP / BOM Sync", "Sales Spec Clarity", "Workstation / Hardware"])
        f_txt = st.text_input("Component part number / symbol needed:", placeholder="e.g., LS ELECTRIC Metasol MC-150a contactor + 2NO/2NC block")
        if st.button("📤 Dispatch Request to Manager Queue", use_container_width=True):
            if f_txt.strip():
                st.session_state.friction_logs.insert(0, {
                    "date": "Just Now",
                    "engineer": active_eng.split(" (")[0],
                    "category": f_cat,
                    "issue": f_txt.strip(),
                    "status": "Queued for Manager Deduplication & Vendor Dispatch",
                })
                st.session_state.demo_dirty = True
                st.success("Logged to Wes's Manager Queue for deduplication & external vendor dispatch!")

# =========================================================
# VIEW 5: LIVE PROJECT FILE / ARTIFACT PREVIEW (DEMO LINK TARGET)
# =========================================================
elif selected_key == "artifact":
    render_view_guide(
        title="Live Project File, Folder & Deliverable Preview (Zero-Surveillance Artifact Link)",
        purpose="Demonstrates what happens when a Manager, COO, or Peer Reviewer clicks the file link on a designer's task card—showing the exact folder path, drawing revision, checkpoints, and structured BOM/schematic metadata.",
        steps=[
            ("Step 1 — Switch Any Project File", "Use the dropdown below (or click a file button from any task card) to inspect sample 3-line schematics, ERP BOMs, or mechanical clearance sheets."),
            ("Step 2 — Verify Checkpoint & Revision State", "See the designer's live checkpoint progress, 1-line status note, and network vault folder path."),
            ("Step 3 — Jump Back to Any Role", "Use the quick navigation buttons below to return to the Design Engineer, Manager, or COO view."),
        ],
    )

    all_tasks = st.session_state.daily_tasks
    task_ids = [t["task_id"] for t in all_tasks]
    default_art = st.session_state.get("selected_artifact_id", "T-103")
    if default_art not in task_ids:
        default_art = task_ids[0]

    sel_art_id = st.selectbox(
        "Select Linked Project File / Task Artifact to Inspect:",
        options=task_ids,
        index=task_ids.index(default_art),
        format_func=lambda tid: next(
            f"{t['req_id']} ({t['task_id']}) — {t['file_name']} [{t['owner'].split(' (')[0]}]"
            for t in all_tasks
            if t["task_id"] == tid
        ),
    )
    st.session_state.selected_artifact_id = sel_art_id
    art_task = next(t for t in all_tasks if t["task_id"] == sel_art_id)
    art_info = art_task.get("sample_artifact", {})

    checks = art_task.get("checkpoints", [])
    done_c = sum(1 for c in checks if c["done"])
    total_c = max(len(checks), 1)

    c_meta, c_qr_art = st.columns([2.4, 0.8])
    with c_meta:
        st.markdown(f"""
        <div class="workbench-card">
            <div style="font-size:0.82rem; font-weight:700; color:#1d4ed8;">{art_info.get('doc_type', 'Switchgear Deliverable')} • {art_info.get('revision', 'Rev A')}</div>
            <h4 style="margin:4px 0;">📄 {art_task['file_name']}</h4>
            <div class="file-path-box">📂 Vault Folder Path: <strong>{art_task['folder_path']}</strong></div>
            <div><span class="owner-chip">👤 Designer: {art_task['owner']}</span> <span class="pts-chip">Stage: {art_task['status']}</span> <span class="pts-chip">Checkpoints: {done_c}/{total_c}</span></div>
            <div class="note-pulse-box">💬 <strong>Designer Pulse Note:</strong> "{art_task.get('working_note', '')}"</div>
        </div>
        """, unsafe_allow_html=True)
    with c_qr_art:
        art_url = f"{st.session_state.base_app_url.rstrip('/')}/?view=artifact&artifact={sel_art_id}"
        st.caption("Direct File QR Link")
        st.image(make_qr_bytes(art_url), width=110)

    st.markdown(f"**Deliverable Summary:** {art_info.get('summary', '')}")
    if art_info.get("rows"):
        st.dataframe(pd.DataFrame(art_info["rows"]), use_container_width=True, hide_index=True)

    st.markdown("**Sub-Deliverable Checkpoints:**")
    for c_item in checks:
        st.write(f"{'✅' if c_item['done'] else '⬜'} {c_item['label']}")

    nav1, nav2, nav3 = st.columns(3)
    if nav1.button("⚡ Back to Design Engineer View", use_container_width=True):
        st.query_params["view"] = "engineer"
        st.rerun()
    if nav2.button("🧭 Back to Manager View", use_container_width=True):
        st.query_params["view"] = "manager"
        st.rerun()
    if nav3.button("🏢 Back to COO View", use_container_width=True):
        st.query_params["view"] = "coo"
        st.rerun()

# =========================================================
# VIEW 6: CROSS-TEAM MCM SYNC (SALES, MECH & SHOP FLOOR)
# =========================================================
elif selected_key == "cross_team":
    render_view_guide(
        title="Cross-Department Alignment & Live MCM Arena Board (Sales, Mechanical & Shop Floor)",
        purpose="Gives Sales, Mechanical Engineering, Purchasing, and Enoch Shop-Floor leads a shared visual card board so handoffs happen cleanly before fabrication.",
        steps=[
            ("Gate 1 — Sales Input", "Verify that single-line diagrams, kAIC fault ratings, and NEMA footprints are locked before a job enters the engineering sprint."),
            ("Gate 2 — Mechanical Sync", "Confirm copper busbar phase clearances and 2D/3D Master Library footprints with Mechanical Engineering prior to sheet-metal release."),
            ("Gate 3 — Visual Arena Board", "Inspect the live 6-stage MCM Arena board below to see which lineups are approaching Long-Lead BOM Release or Enoch Fabrication."),
        ],
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("#### 1. Sales 'Definition of Ready'")
        st.caption("Prevents incomplete quotes from stalling engineering sprints:")
        st.checkbox("Single-Line Diagram & Voltage/kAIC Confirmed", value=True)
        st.checkbox("NEMA 1 / NEMA 3R / Sheltered Aisle Footprint Defined", value=True)
        st.checkbox("Customer Spec Exceptions Reviewed", value=True)
        st.checkbox("Required Submittal & Delivery Dates Locked", value=True)
    with c2:
        st.markdown("#### 2. Mechanical & Sheet-Metal Sync")
        st.caption("Eliminates busbar & breaker clearance collisions:")
        st.info("• **MCM-2601:** Copper busbar phase clearance & Master Library breaker footprints verified with Ahmed & Ignacio.\n• **MCM-2602:** N3R gasket & louver cutout drawing linked.")
    with c3:
        st.markdown("#### 3. Shop-Floor & Quality Loop")
        st.caption("Tracks field/fabrication RFIs back to Peer QC:")
        st.metric("Shop-Floor Engineering RFIs (This Month)", "3", "-5 vs Prior Month")
        st.write("Every shop-floor redline updates the **Internal Peer QC Checklist** so the same issue never repeats twice.")

    st.divider()
    st.markdown("#### Live Cross-Department MCM Arena Board")
    render_visual_arena_board(board_key="cross_board")

# =========================================================
# VIEW 7: FIRST 90-DAY 'NO-SHOCK' ROLLOUT PLAN
# =========================================================
elif selected_key == "rollout_90":
    render_view_guide(
        title="First 90-Day 'No-Shock' Implementation Roadmap",
        purpose="Builds trust with Ahmed, Ignacio, Victoire, and the broader design engineering team first—fixing daily friction, recognizing craftsmanship, and introducing sprint metrics without disrupting Enoch deliveries.",
        steps=[
            ("Days 1–30", "Centralize symbol requests to the external library team, lock a shared library path, and launch peer kudos & zero-surveillance file links."),
            ("Days 31–60", "Launch 10-minute QR standups, daily task pull-boards, automated library-to-ERP Gate 1 BOM exports, and Peer QC checklists."),
            ("Days 61–90", "Deliver predictable sprint velocity forecasts to Sales & Operations, pair engineers for cross-training, and tie quarterly craftsmanship awards to BI stats."),
        ],
    )

    p1, p2, p3 = st.columns(3, gap="medium")
    with p1:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 1–30: External Library SLA & People First")
        st.markdown("""
        * **Zero Process Shock:** Keep active deliveries moving without disrupting engineers with heavy meetings.
        * **People-First Recognition:** Launch peer shoutouts and craftsmanship badges so engineers see the system celebrates quality work, not micromanagement.
        * **Govern the External Symbol Library Team:** Route all symbol requests through a single deduplicated queue, pre-batch new parts during Contract & Spec Intake, and enforce a 48-hr SLA.
        * **Visual Workflow & File Links:** Map active LV/MV jobs onto the 6-stage MCM Arena board with standardized Vault folder/file links.
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with p2:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 31–60: Cadence & Library-to-ERP Gates")
        st.markdown("""
        * **10-Minute QR Daily Standups:** Fast, focused check-ins where designers pull achievable daily tasks, update file revisions/checkpoints, and clear blockers.
        * **SMART Requirement Breakdown:** Break multi-week switchgear lineups into single-day tasks with explicit next-department handoff tags.
        * **Long-Lead BOM Release (ERP):** Enforce eBOM extraction directly from verified external-library blocks into Oracle ERP for long-lead breakers and relays.
        * **Peer QC & Mechanical Sync:** Launch standardized schematic, Kirk-key interlock, and busbar clearance reviews before fabrication release.
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with p3:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 61–90: Velocity, Pairing & Spot Awards")
        st.markdown("""
        * **Predictable Sprint Velocity:** Give Byron, Sales, and Production reliable engineering capacity forecasts for the new Enoch plant.
        * **Skill-Matrix Cross-Training:** Pair Ahmed, Ignacio, and Victoire across electrical and mechanical sub-assemblies to eliminate single points of failure.
        * **AI Telemetry & Quarterly Craftsmanship Awards:** Use sprint velocity, first-pass QC, and cycle-time stats to guide hiring/automation and award quarterly COO spot bonuses.
        """)
        st.markdown("</div>", unsafe_allow_html=True)