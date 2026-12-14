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
# MCM-TAILORED STAGES & DAILY TASK LANES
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

# ---------------------------------------------------------
# HELPER FUNCTIONS: QR, GUIDES, VIDEO & KANBAN BOARDS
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

def render_visual_arena_board(board_key: str, filter_owner: str = "All Designers"):
    """
    Renders the 6-column MCM Cross-Department Arena Kanban Board (used by COO, Manager, and Cross-Team views)
    with both an interactive HTML5 drag-and-drop canvas and synchronized 1-click stage movement cards.
    """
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
            .col.drag-over {{
                background: #dbeafe;
                border-color: #2563eb;
            }}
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

# ---------------------------------------------------------
# DEFAULT SEED DATA (PARENT REQUIREMENTS + DAILY TASKS)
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
        "name": "Alex Rivera (Sr. Design Eng)",
        "capacity_hrs": 40,
        "assigned_hrs": 32,
        "velocity_avg": 18,
        "skills": {
            "LV/EUSERC (UL 891)": 5,
            "MV Metal-Clad (38kV)": 5,
            "Protective Relaying": 4,
            "Kirk-Key Interlocks": 5,
            "Master CAD Library": 4,
        },
        "growth_plan": "Focus 100% on 15kV/38kV protection & interlock architecture while offloading custom symbol creation to the $50K/yr external library team.",
        "tool_need": "Dual 32\" 4K monitors + pre-sprint symbol check on incoming MV specs",
    },
    {
        "name": "Jordan Vance (Design Eng II)",
        "capacity_hrs": 40,
        "assigned_hrs": 28,
        "velocity_avg": 13,
        "skills": {
            "LV/EUSERC (UL 891)": 4,
            "MV Metal-Clad (38kV)": 3,
            "Protective Relaying": 3,
            "Kirk-Key Interlocks": 3,
            "Master CAD Library": 5,
        },
        "growth_plan": "Own CAD-to-ERP BOM validation from external library blocks while shadowing Alex on ANSI C37.20.2 MV trip schematics.",
        "tool_need": "1-click symbol request ticket routed to external ECAD library vendor",
    },
    {
        "name": "Taylor Brooks (Jr. Design Eng)",
        "capacity_hrs": 40,
        "assigned_hrs": 24,
        "velocity_avg": 9,
        "skills": {
            "LV/EUSERC (UL 891)": 4,
            "MV Metal-Clad (38kV)": 2,
            "Protective Relaying": 2,
            "Kirk-Key Interlocks": 2,
            "Master CAD Library": 4,
        },
        "growth_plan": "Assemble EUSERC & UL 891 switchboards using standardized Master Library blocks; complete busbar clearance bootcamp.",
        "tool_need": "Locked read-only Master Library path + 12-point Peer QC schematic checklist",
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
        "owner": "Alex Rivera (Sr. Design Eng)",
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
        "owner": "Jordan Vance (Design Eng II)",
        "stage": "2. Long-Lead BOM Release (ERP)",
        "erp_synced": False,
        "library_compliant": True,
        "blocker": "Waiting on customer EOR confirmation on generator PLC Modbus register map",
        "smart": {
            "S": "Release long-lead ACB breakers, SEL relays, and NEMA 3R enclosure steel BOM to Oracle ERP.",
            "M": "All 3 daily tasks completed with verified vendor SKUs and 0 manual BOM re-typing.",
            "A": "5 pts (3 daily tasks) paired with 2-hr senior review.",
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
        "owner": "Taylor Brooks (Jr. Design Eng)",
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
        "owner": "Alex Rivera (Sr. Design Eng)",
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
    # MCM-2601 Daily Tasks (Alex Rivera)
    {
        "task_id": "T-101",
        "req_id": "MCM-2601",
        "owner": "Alex Rivera (Sr. Design Eng)",
        "title": "Export 15kV vacuum breaker & SEL relay long-lead BOM to Oracle ERP",
        "est_hrs": 4,
        "next_arena": "Purchasing / Oracle ERP",
        "status": DESIGNER_DAILY_LANES[2],
    },
    {
        "task_id": "T-102",
        "req_id": "MCM-2601",
        "owner": "Alex Rivera (Sr. Design Eng)",
        "title": "Verify busbar phase clearance & breaker cubicle footprint with Mechanical",
        "est_hrs": 4,
        "next_arena": "Mechanical / Sheet-Metal",
        "status": DESIGNER_DAILY_LANES[2],
    },
    {
        "task_id": "T-103",
        "req_id": "MCM-2601",
        "owner": "Alex Rivera (Sr. Design Eng)",
        "title": "Draft 3-line CT/PT protection schematics & 6-key Kirk interlock logic",
        "est_hrs": 6,
        "next_arena": "Peer QC / Sr. Engineer",
        "status": DESIGNER_DAILY_LANES[1],
    },
    {
        "task_id": "T-104",
        "req_id": "MCM-2601",
        "owner": "Alex Rivera (Sr. Design Eng)",
        "title": "Generate terminal block wire From/To schedule & final submittal packet",
        "est_hrs": 5,
        "next_arena": "Customer Submittal Desk",
        "status": DESIGNER_DAILY_LANES[0],
    },
    # MCM-2602 Daily Tasks (Jordan Vance)
    {
        "task_id": "T-201",
        "req_id": "MCM-2602",
        "owner": "Jordan Vance (Design Eng II)",
        "title": "Verify LS ELECTRIC Susol ACB & NEMA 3R enclosure SKUs in Master Library",
        "est_hrs": 4,
        "next_arena": "Purchasing / Oracle ERP",
        "status": DESIGNER_DAILY_LANES[2],
    },
    {
        "task_id": "T-202",
        "req_id": "MCM-2602",
        "owner": "Jordan Vance (Design Eng II)",
        "title": "Release NEMA 3R gasket & louver sheet-metal cutout drawings",
        "est_hrs": 5,
        "next_arena": "Mechanical / Sheet-Metal",
        "status": DESIGNER_DAILY_LANES[1],
    },
    {
        "task_id": "T-203",
        "req_id": "MCM-2602",
        "owner": "Jordan Vance (Design Eng II)",
        "title": "Complete generator paralleling PLC Modbus I/O schematic",
        "est_hrs": 6,
        "next_arena": "Peer QC / Sr. Engineer",
        "status": DESIGNER_DAILY_LANES[0],
    },
    # MCM-2603 Daily Tasks (Taylor Brooks)
    {
        "task_id": "T-301",
        "req_id": "MCM-2603",
        "owner": "Taylor Brooks (Jr. Design Eng)",
        "title": "Place 4000A EUSERC utility CT compartment & metering blocks from Master Library",
        "est_hrs": 3,
        "next_arena": "Peer QC / Sr. Engineer",
        "status": DESIGNER_DAILY_LANES[2],
    },
    {
        "task_id": "T-302",
        "req_id": "MCM-2603",
        "owner": "Taylor Brooks (Jr. Design Eng)",
        "title": "Draft front elevation & copper busbar phase detail",
        "est_hrs": 4,
        "next_arena": "Mechanical / Sheet-Metal",
        "status": DESIGNER_DAILY_LANES[1],
    },
    {
        "task_id": "T-303",
        "req_id": "MCM-2603",
        "owner": "Taylor Brooks (Jr. Design Eng)",
        "title": "Run 12-point UL 891 self-check & package customer approval drawing",
        "est_hrs": 3,
        "next_arena": "Customer Submittal Desk",
        "status": DESIGNER_DAILY_LANES[0],
    },
    # MCM-2604 Daily Tasks (Alex Rivera)
    {
        "task_id": "T-401",
        "req_id": "MCM-2604",
        "owner": "Alex Rivera (Sr. Design Eng)",
        "title": "Audit 38kV relay spec & batch missing symbols to $50K/yr external vendor",
        "est_hrs": 4,
        "next_arena": "$50K/yr External Library Team",
        "status": DESIGNER_DAILY_LANES[0],
    },
    {
        "task_id": "T-402",
        "req_id": "MCM-2604",
        "owner": "Alex Rivera (Sr. Design Eng)",
        "title": "Lock sheltered-aisle PDC skid footprint & shipping split locations",
        "est_hrs": 5,
        "next_arena": "Mechanical / Sheet-Metal",
        "status": DESIGNER_DAILY_LANES[0],
    },
]

DEFAULT_FRICTION_LOGS = [
    {
        "date": "Today",
        "engineer": "Jordan Vance",
        "category": "$50K/yr External Library SLA",
        "issue": "Request LS ELECTRIC Susol 1600A ACB auxiliary contact schematic & 2D footprint block (Target SLA: 48 hrs)",
        "status": "Dispatched to External Vendor",
    },
    {
        "date": "Yesterday",
        "engineer": "Taylor Brooks",
        "category": "Sales Handoff",
        "issue": "Missing utility short-circuit available fault current (kAIC) on incoming quote packet",
        "status": "Sales Gate Added",
    },
]

def init_or_reset_demo_state(reset_to_hub: bool = False):
    st.session_state.erp_config = copy.deepcopy(DEFAULT_ERP_CONFIG)
    st.session_state.engineers = copy.deepcopy(DEFAULT_ENGINEERS)
    st.session_state.backlog_items = copy.deepcopy(DEFAULT_BACKLOG_ITEMS)
    st.session_state.daily_tasks = copy.deepcopy(DEFAULT_DAILY_TASKS)
    st.session_state.friction_logs = copy.deepcopy(DEFAULT_FRICTION_LOGS)
    st.session_state.erp_sync_history = []
    st.session_state.selected_req_id = "MCM-2601"
    st.session_state.demo_dirty = False
    if reset_to_hub:
        st.query_params["view"] = "hub"

if "base_app_url" not in st.session_state:
    st.session_state.base_app_url = "https://mcm-scrum-demo.streamlit.app"

if "backlog_items" not in st.session_state or "daily_tasks" not in st.session_state:
    init_or_reset_demo_state(reset_to_hub=False)

# ---------------------------------------------------------
# QUERY PARAM ROUTING FOR QR CODES
# ---------------------------------------------------------
VIEW_OPTIONS = {
    "hub": "📱 Presentation QR Hub (Start Here)",
    "coo": "🏢 Byron Black (COO / Executive & ERP Bridge)",
    "manager": "🧭 Wes Johnson (Engineering Manager & Coaching)",
    "engineer": "⚡ Design Engineer (Daily Tasks & Handoffs)",
    "cross_team": "🤝 Cross-Team MCM Sync (Sales, Mech & Fab)",
    "rollout_90": "🗓️ First 90-Day 'No-Shock' Rollout Plan",
}

qp_view = st.query_params.get("view", "hub")
if qp_view not in VIEW_OPTIONS:
    qp_view = "hub"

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
        purpose="Connects MCM's $50K/yr external symbol library team, Design Engineering daily tasks, and cross-department handoffs through role-specific QR workflows.",
        steps=[
            ("Step 1 — Scan", "Point a phone camera at the Master QR Code on the left (or any Role QR Code on the right) to launch that perspective on mobile."),
            ("Step 2 — Test the 2-Tier Flow", "In the Design Engineer view, click a Requirement Card, pull a daily task into Today's Focus, complete it to pass to Purchasing/Mechanical/Peer QC, and release the finished lineup."),
            ("Step 3 — Reset Anytime", "Click 'Reset Demo to Default State' in the left sidebar to restore all baseline projects, daily tasks, and metrics."),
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
            "**Live Sync:** Every role shares live state—completing daily tasks or releasing a requirement package in the Design Engineer view immediately updates the Executive and Manager boards."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_roles:
        r1, r2 = st.columns(2)
        role_cards = [
            ("coo", "🏢 Byron Black (COO / Executive)", "Track $50K/yr External Library ROI & SLA, live MCM Arena pipeline status, and test validated eBOM-to-ERP staging."),
            ("manager", "🧭 Wes Johnson (Eng. Manager)", "Visual MCM Arena board by designer, Business Value scoring, external symbol vendor SLA queue, and engineer coaching."),
            ("engineer", "⚡ Design Engineer (Daily Tasks)", "Click a Requirement Card to view achievable daily tasks, pull one for today, complete & route to Purchasing/Mech/QC, and release finished lineups."),
            ("cross_team", "🤝 Sales, Mech & Shop Floor", "Live cross-department handoff board showing Sales intake, Long-Lead BOMs, Peer QC, and Enoch Fabrication release."),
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
# VIEW 2: BYRON BLACK (COO / EXECUTIVE & ERP BRIDGE)
# =========================================================
elif selected_key == "coo":
    render_view_guide(
        title="Executive Throughput, $50K/Yr Library ROI & ERP Staging Bridge (COO View)",
        purpose="Maximizes ROI on MCM's $50K/yr external symbol library retainer by tying vendor SLA tracking directly to pre-sprint triage and clean ERP BOM releases.",
        steps=[
            ("Step 1 — Review ROI & KPIs", "Check the executive strip for $50K/yr External Library ROI (eng hrs saved & 38-hr vendor SLA), ERP BOM readiness, and Peer QC pass rate."),
            ("Step 2 — Test ERP Sync", "Select your target ERP, pick a switchgear lineup, and click 'Simulate ERP Staging Sync' to verify that external-library blocks pass cleanly into ERP."),
            ("Step 3 — Inspect Live MCM Arena Pipeline", "Switch tabs to inspect Business Value rankings or view the live 6-stage MCM Arena board across all designers."),
        ],
    )

    render_video_guide("🎬 Watch Quick Video Guide: COO Executive & ERP Bridge Workflow", "coo_walkthrough.mp4")

    open_blockers = sum(1 for i in st.session_state.backlog_items if i["blocker"].strip())
    synced_count = sum(1 for i in st.session_state.backlog_items if i["erp_synced"])
    total_pts = sum(i["story_points"] for i in st.session_state.backlog_items)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("$50K/Yr Library ROI", "~1,150 Eng Hrs Saved", "38-Hr Avg Vendor SLA")
    m2.metric("ERP BOM Gate Synced", f"{synced_count} / {len(st.session_state.backlog_items)}", "Auto-Extracted from Library")
    m3.metric("First-Pass Peer QC Rate", "91%", "-38% Shop-Floor RFIs")
    m4.metric("Active Sprint Scope", f"{total_pts} pts", f"{open_blockers} Blocker(s) Escalated")

    st.divider()
    tab_erp, tab_bv, tab_board = st.tabs([
        "🔌 1. Live ERP Bridge & Library Gate",
        "📊 2. Business Value vs. Engineering Effort",
        "🗂️ 3. Live Visual MCM Arena Pipeline",
    ])

    with tab_erp:
        st.markdown("#### External Symbol Library → ERP Staging Handshake")
        st.write(
            "Ensures every component built by MCM's $50K/yr external library team carries a verified ERP SKU and footprint "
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
                "external_library_retainer_sla": "ACTIVE_48HR_TURNAROUND",
                "bom_extraction_source": "ECAD_Master_Library_AutoBOM",
                "long_lead_bom_released": job_obj["erp_synced"],
                "standards_gate": ["UL_891", "ANSI_C37_20_2", "NEC_408"],
                "assigned_lead": job_obj["owner"],
                "open_impediments": job_obj["blocker"] or "NONE",
            }
            st.markdown("**Structured ERP / BI Payload Preview (JSON):**")
            st.json(payload)

    with tab_bv:
        st.markdown("#### Prioritizing Engineering Capacity by Business Value")
        df_bv = pd.DataFrame([
            {
                "Job ID": i["id"],
                "Project": i["title"],
                "Business Value (1-100)": i["business_value"],
                "Effort (Story Pts)": i["story_points"],
                "Daily Tasks Done": f"{get_req_task_stats(i['id'])[0]}/{get_req_task_stats(i['id'])[1]}",
                "Library Symbols Ready": "✅ Ready" if i.get("library_compliant", True) else "⏳ Pre-Sprint Vendor Queue",
                "MCM Arena Stage": i["stage"],
                "Lead Engineer": i["owner"],
            }
            for i in st.session_state.backlog_items
        ]).sort_values(by="Business Value (1-100)", ascending=False)
        st.dataframe(df_bv, use_container_width=True, hide_index=True)

    with tab_board:
        st.markdown("#### Executive Visual Snapshot — All Active Switchgear Lineups Across MCM Arenas")
        render_visual_arena_board(board_key="coo_board")

# =========================================================
# VIEW 3: WES JOHNSON (ENGINEERING MANAGER & COACHING)
# =========================================================
elif selected_key == "manager":
    render_view_guide(
        title="Engineering Manager Command Center (MCM Arena Board, Library SLA & Coaching)",
        purpose="Gives at-a-glance visibility into what every design engineer is working on across all 6 MCM Arenas while governing the $50K/yr external symbol team.",
        steps=[
            ("Step 1 — Visual MCM Arena Board", "Use Tab 1 to see every switchgear requirement across MCM stages, filter by designer, drag cards between arenas, or advance stages in 1 click."),
            ("Step 2 — Assign Value & Break Out Daily Tasks", "Use Tabs 2 & 3 to score Business Value, assign engineers, or add new switchgear deliverables with daily tasks."),
            ("Step 3 — Govern Library SLA & Coach", "Use Tabs 4 & 5 to review the Competency Heatmap and triage $50K/yr external symbol vendor requests."),
        ],
    )

    render_video_guide("🎬 Watch Quick Video Guide: Engineering Manager Daily & Sprint Workflow", "manager_walkthrough.mp4")

    t_board, t_assign, t_new, t_skills, t_tools = st.tabs([
        "🗂️ 1. Visual MCM Arena Board",
        "🎯 2. Assign Value & Engineer Fit",
        "➕ 3. Add Requirement & Daily Tasks",
        "📈 4. Competency Matrix & Coaching",
        "🛠️ 5. $50K/Yr Library SLA & Friction",
    ])

    with t_board:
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
            "- **Highest Velocity (Tight Deadline):** *Alex Rivera* (5/5 MV Metal-Clad & Interlocks, 8 hrs open capacity)\n"
            "- **Best Library-to-ERP Automation Fit:** *Jordan Vance* (5/5 Master CAD Library & automated BOM export)"
        )

        if st.button("💾 Update Sprint Priority & Assignment", type="primary"):
            st.session_state.backlog_items[chosen_idx]["business_value"] = new_bv
            st.session_state.backlog_items[chosen_idx]["story_points"] = new_pts
            st.session_state.backlog_items[chosen_idx]["owner"] = new_owner
            # Reassign uncompleted daily tasks to the new owner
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
            n_task1 = st.text_input("Daily Task 1 (Ready to Pull)", value="Export long-lead 2000A drawout breaker BOM to Oracle ERP")
            n_task2 = st.text_input("Daily Task 2 (Ready to Pull)", value="Draft 1-line & 3-line protection schematics using Master Library")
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
                    st.session_state.daily_tasks.append({
                        "task_id": f"T-{len(st.session_state.daily_tasks) + 501}",
                        "req_id": clean_id,
                        "owner": n_owner,
                        "title": n_task1.strip(),
                        "est_hrs": 4,
                        "next_arena": "Purchasing / Oracle ERP",
                        "status": DESIGNER_DAILY_LANES[0],
                    })
                if n_task2.strip():
                    st.session_state.daily_tasks.append({
                        "task_id": f"T-{len(st.session_state.daily_tasks) + 502}",
                        "req_id": clean_id,
                        "owner": n_owner,
                        "title": n_task2.strip(),
                        "est_hrs": 5,
                        "next_arena": "Peer QC / Sr. Engineer",
                        "status": DESIGNER_DAILY_LANES[0],
                    })
                st.session_state.demo_dirty = True
                st.success(f"Added {clean_id} and its daily tasks! Check the Design Engineer view to pull them.")

    with t_skills:
        st.markdown("#### Switchgear Engineering Competency Heatmap & Growth Roadmap")
        skill_rows = []
        for e in st.session_state.engineers:
            row = {
                "Engineer": e["name"],
                "Avg Sprint Velocity": f"{e['velocity_avg']} pts",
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
        st.markdown("#### $50K/Yr External Library SLA Queue & Engineer Tool Requests")
        st.caption("All symbol requests are deduplicated and paired with ERP SKUs before dispatching to the external library vendor.")
        st.dataframe(pd.DataFrame(st.session_state.friction_logs), use_container_width=True, hide_index=True)

# =========================================================
# VIEW 4: DESIGN ENGINEER (2-TIER: REQUIREMENT -> DAILY TASKS)
# =========================================================
elif selected_key == "engineer":
    render_view_guide(
        title="Design Engineer Daily Workspace (Requirement Cards → Achievable Daily Tasks)",
        purpose="Focuses each designer on bite-sized daily tasks rather than company-wide stages—showing exactly what to pull next, what to finish today, and which MCM department receives each completed deliverable.",
        steps=[
            ("Step 1 — Tap Your Name & Select a Requirement Card", "Pick your name below, then click any active Product Owner / Switchgear Requirement Card to load its achievable daily tasks."),
            ("Step 2 — Pull a Daily Task into 'Today's Focus'", "Grab a single-day task from 'Available Daily Tasks' when you have capacity—when you finish it, move it to 'Done & Passed to Next MCM Team' to route it to Purchasing, Mechanical, or Peer QC."),
            ("Step 3 — Release Finished Requirement to Next MCM Arena", "Once all daily tasks on a Requirement Card are Done, click 'Release Package to Next MCM Arena' to hand off the full lineup."),
        ],
    )

    render_video_guide("🎬 Watch Quick Video Guide: How to Use the Design Engineer View", "engineer_walkthrough.mp4")

    # Top Bar: Designer Login + QR
    c_login, c_qr = st.columns([2.4, 0.8])
    with c_login:
        active_eng = st.selectbox(
            "Step 1A — Quick QR Standup Check-In (Tap Your Name):",
            [e["name"] for e in st.session_state.engineers],
        )
        eng_profile = next(e for e in st.session_state.engineers if e["name"] == active_eng)
        my_reqs = [i for i in st.session_state.backlog_items if i["owner"] == active_eng]
        if not my_reqs:
            my_reqs = st.session_state.backlog_items
        st.progress(
            eng_profile["assigned_hrs"] / eng_profile["capacity_hrs"],
            text=f"Sprint Capacity: {eng_profile['assigned_hrs']} / {eng_profile['capacity_hrs']} hrs allocated • {len(my_reqs)} Active Requirement Card(s)",
        )
    with c_qr:
        st.caption("Standup QR (`?view=engineer`)")
        st.image(make_qr_bytes(f"{st.session_state.base_app_url.rstrip('/')}/?view=engineer"), width=105)

    st.divider()

    # ---------------------------------------------------------
    # TIER 1: PRODUCT OWNER / SWITCHGEAR REQUIREMENT CARDS
    # ---------------------------------------------------------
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

    # Unlock Next-Arena Handoff if all daily tasks are completed!
    if total_cnt > 0 and done_cnt == total_cnt:
        curr_stage_i = MCM_ARENA_STAGES.index(active_req["stage"])
        if curr_stage_i < len(MCM_ARENA_STAGES) - 1:
            next_arena_name = MCM_ARENA_STAGES[curr_stage_i + 1]
            st.success(f"🎉 All {total_cnt} daily tasks for **{active_req['id']}** are complete! Ready to pass to **{next_arena_name}**.")
            if st.button(f"🚀 Release {active_req['id']} Package → {next_arena_name}", type="primary", use_container_width=True):
                st.session_state.backlog_items[active_req_idx]["stage"] = next_arena_name
                st.session_state.demo_dirty = True
                st.toast(f"Released {active_req['id']} to {next_arena_name}!")
                st.rerun()
        else:
            st.success(f"✅ **{active_req['id']}** has already been released to **{active_req['stage']}**!")

    st.divider()

    # ---------------------------------------------------------
    # TIER 2: 3-COLUMN DAILY ACHIEVABLE TASK BOARD
    # ---------------------------------------------------------
    st.markdown(f"#### Step 2 — Achievable Daily Tasks for `{active_req['id']}` (Pull → Focus Today → Pass to Next MCM Team)")

    req_tasks = [t for t in st.session_state.daily_tasks if t["req_id"] == active_req["id"]]

    # Visual HTML5 Drag-and-Drop Sandbox for the 3 Daily Lanes
    with st.expander("🖱️ Interactive Drag-and-Drop Daily Task Sandbox (Drag Tasks Across Today's Lanes)", expanded=True):
        st.caption("Drag a daily task from 'Available Daily Tasks' into 'Today's Focus', then into 'Done & Passed to Next MCM Team'—or use the 1-click buttons right below to commit progress.")
        tasks_json = json.dumps([
            {
                "id": t["task_id"],
                "title": t["title"],
                "hrs": t["est_hrs"],
                "next_arena": t["next_arena"],
                "status": t["status"],
            }
            for t in req_tasks
        ])
        lanes_json = json.dumps(DESIGNER_DAILY_LANES)

        daily_dnd_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
            body {{ margin: 0; padding: 6px; background: #f1f5f9; }}
            .board {{
                display: grid;
                grid-template-columns: repeat(3, minmax(230px, 1fr));
                gap: 12px;
            }}
            .col {{
                background: #e2e8f0;
                border-radius: 10px;
                padding: 10px;
                min-height: 235px;
                border: 2px dashed transparent;
                transition: all 0.15s ease;
            }}
            .col.drag-over {{ background: #dbeafe; border-color: #2563eb; }}
            .col-head {{
                background: #0f172a;
                color: #ffffff;
                font-size: 12px;
                font-weight: 700;
                padding: 8px 10px;
                border-radius: 7px;
                margin-bottom: 9px;
                border-top: 3px solid #38bdf8;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .count-pill {{
                background: #1e3a8a;
                color: #93c5fd;
                padding: 1px 7px;
                border-radius: 999px;
                font-size: 11px;
            }}
            .card {{
                background: #ffffff;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                border-left: 5px solid #2563eb;
                border-radius: 8px;
                padding: 10px;
                margin-bottom: 8px;
                cursor: grab;
                box-shadow: 0 2px 4px rgba(15,23,42,0.08);
            }}
            .card.focus {{ border-left-color: #d97706; background: #fffbeb; }}
            .card.done {{ border-left-color: #16a34a; background: #f0fdf4; }}
            .card:hover {{ transform: translateY(-2px); box-shadow: 0 5px 12px rgba(15,23,42,0.14); }}
            .t-id {{ font-size: 10.5px; font-weight: 800; color: #1d4ed8; }}
            .t-title {{ font-size: 12.5px; font-weight: 700; color: #0f172a; margin: 4px 0 6px 0; line-height: 1.35; }}
            .handoff {{
                display: inline-block;
                background: #fef3c7;
                color: #92400e;
                border: 1px solid #fcd34d;
                font-size: 10.5px;
                font-weight: 700;
                padding: 2px 7px;
                border-radius: 6px;
            }}
            .card.done .handoff {{
                background: #dcfce7;
                color: #166534;
                border-color: #86efac;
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
            const lanes = {lanes_json};
            let tasks = {tasks_json};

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
                lanes.forEach((lane, lIdx) => {{
                    const laneTasks = tasks.filter(t => t.status === lane);
                    const col = document.createElement("div");
                    col.className = "col";

                    col.addEventListener("dragover", e => {{ e.preventDefault(); col.classList.add("drag-over"); }});
                    col.addEventListener("dragleave", () => col.classList.remove("drag-over"));
                    col.addEventListener("drop", e => {{
                        e.preventDefault();
                        col.classList.remove("drag-over");
                        const tId = e.dataTransfer.getData("text/plain");
                        const target = tasks.find(t => t.id === tId);
                        if (target && target.status !== lane) {{
                            target.status = lane;
                            render();
                            showToast(target.id + " → " + lane);
                        }}
                    }});

                    const head = document.createElement("div");
                    head.className = "col-head";
                    head.innerHTML = `<span>${{lane}}</span><span class="count-pill">${{laneTasks.length}}</span>`;
                    col.appendChild(head);

                    laneTasks.forEach(t => {{
                        const card = document.createElement("div");
                        let extraCls = lIdx === 1 ? " focus" : (lIdx === 2 ? " done" : "");
                        card.className = "card" + extraCls;
                        card.draggable = true;
                        card.addEventListener("dragstart", e => e.dataTransfer.setData("text/plain", t.id));
                        const prefix = lIdx === 2 ? "✅ Passed → " : "Next Team → ";
                        card.innerHTML = `
                            <div class="t-id">${{t.id}} • ~${{t.hrs}} hrs</div>
                            <div class="t-title">${{t.title}}</div>
                            <div class="handoff">${{prefix}}${{t.next_arena}}</div>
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
        components.html(daily_dnd_html, height=275, scrolling=True)

    # Synchronized 3-Column Action Lanes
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
                st.markdown(f"""
                <div class="{c_cls}">
                    <div class="kanban-card-meta"><strong>{task['task_id']}</strong> • Est: ~{task['est_hrs']} hrs</div>
                    <div class="kanban-card-title">{task['title']}</div>
                    <div class="{h_cls}">{h_prefix}{task['next_arena']}</div>
                </div>
                """, unsafe_allow_html=True)

                if l_idx == 0:
                    if st.button("▶ Pull into Today's Focus", key=f"pull_{task['task_id']}", use_container_width=True):
                        st.session_state.daily_tasks[real_t_idx]["status"] = DESIGNER_DAILY_LANES[1]
                        st.session_state.demo_dirty = True
                        st.toast(f"Pulled {task['task_id']} into Today's Focus!")
                        st.rerun()
                elif l_idx == 1:
                    b_left, b_right = st.columns(2)
                    if b_left.button("◀ Back", key=f"unpull_{task['task_id']}", use_container_width=True):
                        st.session_state.daily_tasks[real_t_idx]["status"] = DESIGNER_DAILY_LANES[0]
                        st.session_state.demo_dirty = True
                        st.rerun()
                    if b_right.button(f"✅ Done → Pass", key=f"done_{task['task_id']}", use_container_width=True, type="primary"):
                        st.session_state.daily_tasks[real_t_idx]["status"] = DESIGNER_DAILY_LANES[2]
                        st.session_state.demo_dirty = True
                        st.toast(f"Completed {task['task_id']} & passed to {task['next_arena']}!")
                        st.rerun()
                elif l_idx == 2:
                    if st.button("↩ Reopen Task", key=f"reopen_{task['task_id']}", use_container_width=True):
                        st.session_state.daily_tasks[real_t_idx]["status"] = DESIGNER_DAILY_LANES[1]
                        st.session_state.demo_dirty = True
                        st.rerun()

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
        st.markdown("#### Step 3B — Request Symbol from $50K/Yr External Library Team")
        f_cat = st.selectbox("Category:", ["$50K/yr External Library SLA", "ERP / BOM Sync", "Sales Spec Clarity", "Workstation / Hardware"])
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
# VIEW 5: CROSS-TEAM MCM SYNC (SALES, MECH & SHOP FLOOR)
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
        st.info("• **MCM-2601:** Copper busbar phase clearance & Master Library breaker footprints verified with Mechanical.\n• **MCM-2602:** N3R gasket & louver cutout drawing linked.")
    with c3:
        st.markdown("#### 3. Shop-Floor & Quality Loop")
        st.caption("Tracks field/fabrication RFIs back to Peer QC:")
        st.metric("Shop-Floor Engineering RFIs (This Month)", "3", "-5 vs Prior Month")
        st.write("Every shop-floor redline updates the **Internal Peer QC Checklist** so the same issue never repeats twice.")

    st.divider()
    st.markdown("#### Live Cross-Department MCM Arena Board")
    render_visual_arena_board(board_key="cross_board")

# =========================================================
# VIEW 6: FIRST 90-DAY 'NO-SHOCK' ROLLOUT PLAN
# =========================================================
elif selected_key == "rollout_90":
    render_view_guide(
        title="First 90-Day 'No-Shock' Implementation Roadmap",
        purpose="Maximizes ROI on MCM's $50K/yr external library retainer and earns engineer buy-in by fixing daily friction first before introducing sprint metrics.",
        steps=[
            ("Days 1–30", "Centralize symbol requests to the $50K/yr external vendor (eliminating duplicate tickets), lock a shared library path, and baseline cycle times."),
            ("Days 31–60", "Launch 10-minute QR standups, daily task pull-boards, automated library-to-ERP Gate 1 BOM exports, and Peer QC checklists."),
            ("Days 61–90", "Deliver predictable sprint velocity forecasts to Sales & Operations, pair engineers for cross-training, and connect BI reporting."),
        ],
    )

    p1, p2, p3 = st.columns(3, gap="medium")
    with p1:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 1–30: External Library SLA & Friction Removal")
        st.markdown("""
        * **Zero Process Shock:** Keep active deliveries moving without disrupting engineers with heavy meetings.
        * **Govern the $50K/Yr External Library Team:** Route all symbol requests through a single deduplicated queue, pre-batch new parts during Contract & Spec Intake, and enforce a 48-hr vendor SLA.
        * **Visual Workflow Mapping:** Map all active LV/MV jobs onto the 6-stage MCM Arena board to expose hidden bottlenecks.
        * **Baseline Cycle Times:** Measure true days spent in Submittal Drafting, Customer Approval, and ERP BOM release.
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with p2:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 31–60: Cadence & Library-to-ERP Gates")
        st.markdown("""
        * **10-Minute QR Daily Standups:** Fast, focused check-ins where designers pull achievable daily tasks and clear blockers—not micromanagement.
        * **SMART Requirement Breakdown:** Break multi-week switchgear lineups into single-day tasks with explicit next-department handoff tags.
        * **Long-Lead BOM Release (ERP):** Enforce eBOM extraction directly from verified external-library blocks into Oracle ERP for long-lead breakers and relays.
        * **Peer QC & Mechanical Sync:** Launch standardized schematic, Kirk-key interlock, and busbar clearance reviews before fabrication release.
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with p3:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 61–90: Velocity, Pairing & BI Sync")
        st.markdown("""
        * **Predictable Sprint Velocity:** Give Byron, Sales, and Production reliable engineering capacity forecasts for the new Enoch plant.
        * **Skill-Matrix Cross-Training:** Pair senior and junior engineers on targeted sub-assemblies to eliminate single points of failure.
        * **Automated ERP / BI Integration:** Connect validated engineering BOMs, external vendor ROI metrics, and cycle-time KPIs directly into executive dashboards.
        """)
        st.markdown("</div>", unsafe_allow_html=True)