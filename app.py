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
# HELPER FUNCTIONS: QR, GUIDES, VIDEO & VISUAL KANBAN BOARD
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

def render_visual_kanban_board(board_key: str, filter_owner: str = "All Designers"):
    """
    Renders a 6-column visual Switchgear Scrum Kanban Board with:
    1) Interactive HTML5 Drag-and-Drop Sandbox (live visual card dragging across columns)
    2) Synchronized Streamlit Stage Columns with 1-click ◀ / ▶ move buttons & SMART Goal inspection
    """
    items = st.session_state.backlog_items
    if filter_owner != "All Designers":
        visible_items = [i for i in items if i["owner"] == filter_owner]
    else:
        visible_items = items

    # --- A. TRUE DRAG-AND-DROP HTML5 KANBAN CANVAS ---
    with st.expander("🖱️ Interactive Drag-and-Drop Kanban Board (Drag Cards Between Columns)", expanded=True):
        st.caption("Drag any switchgear card into a new Scrum column below to visualize workflow movement, or use the ◀ / ▶ buttons right underneath to commit stage changes to the live database.")
        cards_json = json.dumps([
            {
                "id": i["id"],
                "title": i["title"],
                "owner": i["owner"].split(" (")[0],
                "pts": i["story_points"],
                "bv": i["business_value"],
                "stage": i["stage"],
                "blocker": i["blocker"],
            }
            for i in visible_items
        ])
        stages_json = json.dumps(STAGES)

        dnd_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
            body {{ margin: 0; padding: 6px; background: #f1f5f9; }}
            .board {{
                display: grid;
                grid-template-columns: repeat(6, minmax(175px, 1fr));
                gap: 10px;
                overflow-x: auto;
                padding-bottom: 6px;
            }}
            .col {{
                background: #e2e8f0;
                border-radius: 10px;
                padding: 8px;
                min-height: 270px;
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
                transition: transform 0.12s ease, box-shadow 0.12s ease;
            }}
            .card:hover {{
                transform: translateY(-2px);
                box-shadow: 0 5px 12px rgba(15,23,42,0.14);
            }}
            .card:active {{ cursor: grabbing; opacity: 0.85; }}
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
                stages.forEach((stage, sIdx) => {{
                    const colCards = cards.filter(c => c.stage === stage);
                    const col = document.createElement("div");
                    col.className = "col";
                    col.dataset.stage = stage;

                    col.addEventListener("dragover", e => {{
                        e.preventDefault();
                        col.classList.add("drag-over");
                    }});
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
                        card.addEventListener("dragstart", e => {{
                            e.dataTransfer.setData("text/plain", c.id);
                        }});
                        card.innerHTML = `
                            <div class="card-id">${{c.id}} • BV ${{c.bv}}</div>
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

    # --- B. SYNCHRONIZED STREAMLIT STAGE COLUMNS (PERSISTS STATE ACROSS ALL VIEWS) ---
    st.markdown("##### Live Synced Stage Columns (1-Click Move & SMART Goal Details)")
    cols = st.columns(len(STAGES))
    for s_idx, stage_name in enumerate(STAGES):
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
                card_cls = "kanban-card kanban-card-blocked" if item["blocker"] else "kanban-card"
                short_owner = item["owner"].split(" (")[0]
                status_html = (
                    f'<div class="blocker-badge">🚨 {item["blocker"]}</div>'
                    if item["blocker"]
                    else '<div class="ready-badge">✅ On Track</div>'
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
                        st.session_state.backlog_items[real_idx]["stage"] = STAGES[s_idx - 1]
                        st.session_state.demo_dirty = True
                        st.toast(f"Moved {item['id']} → {STAGES[s_idx - 1]}")
                        st.rerun()
                if s_idx < len(STAGES) - 1:
                    if b2.button("Next ▶", key=f"{board_key}_next_{item['id']}", use_container_width=True):
                        st.session_state.backlog_items[real_idx]["stage"] = STAGES[s_idx + 1]
                        st.session_state.demo_dirty = True
                        st.toast(f"Moved {item['id']} → {STAGES[s_idx + 1]}")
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
# DEFAULT SEED DATA (FOR ONE-CLICK DEMO RESET)
# ---------------------------------------------------------
STAGES = [
    "1. Contract & Spec Review",
    "2. Long-Lead BOM (ERP Gate 1)",
    "3. Submittal Schematics",
    "4. Internal Peer QC & Interlocks",
    "5. Customer / EOR Approval",
    "6. Released to Fabrication (Done)",
]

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
        "stage": "4. Internal Peer QC & Interlocks",
        "erp_synced": True,
        "library_compliant": True,
        "blocker": "",
        "smart": {
            "S": "Finalize 3-line relay protection schematics, CT/PT ratios, and 6-key Kirk interlock logic using Master Library blocks.",
            "M": "100% Master Library block usage (0 ad-hoc blocks), 0 Peer QC redlines, and verified ERP eBOM SKUs.",
            "A": "8 pts (24 hrs) within Alex's 32/40 hr sprint capacity.",
            "R": "Keeps senior engineers designing instead of drawing symbols; protects 14-week LS ELECTRIC breaker delivery.",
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
        "stage": "2. Long-Lead BOM (ERP Gate 1)",
        "erp_synced": False,
        "library_compliant": True,
        "blocker": "Waiting on customer EOR confirmation on generator PLC Modbus register map",
        "smart": {
            "S": "Auto-export long-lead ACB breakers, SEL relays, and NEMA 3R enclosure BOM from Master Library attributes to ERP.",
            "M": "All >8-week lead items committed in ERP with verified vendor SKUs and 0 manual re-typing.",
            "A": "5 pts (16 hrs) paired with 2-hr senior review.",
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
        "stage": "3. Submittal Schematics",
        "erp_synced": True,
        "library_compliant": True,
        "blocker": "",
        "smart": {
            "S": "Assemble front elevation, copper busbar detail, and EUSERC utility CT compartment using standardized Master Library blocks.",
            "M": "Zero utility-code exceptions on internal pre-submittal check.",
            "A": "3 pts (10 hrs) leveraging pre-built EUSERC symbol assemblies.",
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
        "stage": "1. Contract & Spec Review",
        "erp_synced": False,
        "library_compliant": False,
        "blocker": "",
        "smart": {
            "S": "Audit incoming spec for non-standard 38kV relays and batch symbol requests to the $50K/yr external library team prior to Sprint 15.",
            "M": "Signed Definition-of-Ready checklist + 100% external symbol tickets delivered before drafting starts.",
            "A": "8 pts scoped for Sprint 15 kickoff.",
            "R": "Prevents mid-sprint drafting delays on flagship LS ELECTRIC America project.",
            "T": "Next Tuesday 12:00 PM",
        },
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
    st.session_state.friction_logs = copy.deepcopy(DEFAULT_FRICTION_LOGS)
    st.session_state.erp_sync_history = []
    st.session_state.demo_dirty = False
    if reset_to_hub:
        st.query_params["view"] = "hub"

if "base_app_url" not in st.session_state:
    st.session_state.base_app_url = "https://mcm-scrum-demo.streamlit.app"

if "backlog_items" not in st.session_state:
    init_or_reset_demo_state(reset_to_hub=False)

# ---------------------------------------------------------
# QUERY PARAM ROUTING FOR QR CODES
# ---------------------------------------------------------
VIEW_OPTIONS = {
    "hub": "📱 Presentation QR Hub (Start Here)",
    "coo": "🏢 Byron Black (COO / Executive & ERP Bridge)",
    "manager": "🧭 Wes Johnson (Engineering Manager & Coaching)",
    "engineer": "⚡ Design Engineer (QR Standup & SMART Board)",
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
        purpose="Connects MCM's $50K/yr external symbol library team, Design Engineering visual Scrum boards, and ERP BOM releases through role-specific QR workflows.",
        steps=[
            ("Step 1 — Scan", "Point a phone camera at the Master QR Code on the left (or any Role QR Code on the right) to launch that perspective on mobile."),
            ("Step 2 — Drag & Test Live", "Drag cards across Scrum columns in the Manager or Design Engineer views, flag blockers, or simulate an ERP BOM sync in the COO view."),
            ("Step 3 — Reset Anytime", "Click 'Reset Demo to Default State' in the left sidebar to restore all baseline projects and metrics."),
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
            "**Live Sync:** Every role shares live state—moving a card across Scrum stages or flagging a blocker in one view immediately updates the Executive and Manager boards."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_roles:
        r1, r2 = st.columns(2)
        role_cards = [
            ("coo", "🏢 Byron Black (COO / Executive)", "Track $50K/yr External Library ROI & SLA, live Kanban pipeline status, and test validated eBOM-to-ERP staging."),
            ("manager", "🧭 Wes Johnson (Eng. Manager)", "Visual Kanban board by designer, Business Value scoring, external symbol vendor SLA queue, and engineer coaching."),
            ("engineer", "⚡ Design Engineer (Standup QR)", "15-second QR standup: drag cards across Scrum columns, inspect SMART sprint goals, and request external symbols."),
            ("cross_team", "🤝 Sales, Mech & Shop Floor", "Live visual handoff board showing Sales 'Definition of Ready', Mechanical clearances, and Fabrication release status."),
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
            ("Step 1 — Review ROI & KPIs", "Check the executive strip for $50K/yr External Library ROI (eng hrs saved & 38-hr vendor SLA), ERP Gate 1 BOM readiness, and Peer QC pass rate."),
            ("Step 2 — Test ERP Sync", "Select your target ERP, pick a switchgear lineup, and click 'Simulate ERP Staging Sync' to verify that external-library blocks pass cleanly into ERP."),
            ("Step 3 — Inspect Live Visual Pipeline", "Switch tabs to inspect Business Value rankings or view the live 6-stage visual Kanban board across all designers."),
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
        "🗂️ 3. Live Visual Floor Pipeline",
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
            payload = {
                "erp_target": st.session_state.erp_config["system"],
                "timestamp_utc": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                "project_id": job_obj["id"],
                "customer_segment": job_obj["customer"],
                "business_value_score": job_obj["business_value"],
                "scrum_stage": job_obj["stage"],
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
                "Value-to-Effort Ratio": round(i["business_value"] / max(i["story_points"], 1), 1),
                "Library Symbols Ready": "✅ Ready" if i.get("library_compliant", True) else "⏳ Pre-Sprint Vendor Queue",
                "Current Stage": i["stage"],
                "Lead Engineer": i["owner"],
            }
            for i in st.session_state.backlog_items
        ]).sort_values(by="Business Value (1-100)", ascending=False)
        st.dataframe(df_bv, use_container_width=True, hide_index=True)

    with tab_board:
        st.markdown("#### Executive Visual Snapshot — All Active Switchgear Lineups by Stage")
        render_visual_kanban_board(board_key="coo_board")

# =========================================================
# VIEW 3: WES JOHNSON (ENGINEERING MANAGER & COACHING)
# =========================================================
elif selected_key == "manager":
    render_view_guide(
        title="Engineering Manager Command Center (Visual Kanban, Library SLA & Coaching)",
        purpose="Gives at-a-glance visibility into what every design engineer is working on across all 6 Scrum stages while governing the $50K/yr external symbol team.",
        steps=[
            ("Step 1 — Visual Board & Designer Filter", "Use Tab 1 to view all switchgear cards across Scrum stages, filter by designer, drag cards between columns, or advance stages in 1 click."),
            ("Step 2 — Assign Value & Engineer Fit", "Use Tab 2 to score Business Value (1–100), set Story Points, and assign or pair engineers based on velocity and skill fit."),
            ("Step 3 — Add Work & Coach Team", "Use Tabs 3, 4 & 5 to add new switchgear items, review the Competency Heatmap, and triage $50K/yr external symbol requests."),
        ],
    )

    render_video_guide("🎬 Watch Quick Video Guide: Engineering Manager Daily & Sprint Workflow", "manager_walkthrough.mp4")

    t_board, t_assign, t_new, t_skills, t_tools = st.tabs([
        "🗂️ 1. Visual Scrum Board (By Designer)",
        "🎯 2. Assign Value & Engineer Fit",
        "➕ 3. Add Test Backlog Item",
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
            st.caption("Each card shows the assigned designer badge, Story Points, Business Value, and live Blocker status.")
        render_visual_kanban_board(board_key="mgr_board", filter_owner=designer_filter)

    with t_assign:
        st.markdown("#### Assign Priority, Business Value & Best-Fit Engineer")
        job_titles = [f"{i['id']}: {i['title']}" for i in st.session_state.backlog_items]
        chosen_idx = st.selectbox("Select Backlog / Sprint Item:", range(len(job_titles)), format_func=lambda x: job_titles[x])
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
            st.session_state.demo_dirty = True
            st.success(f"Updated {item['id']} → Value: {new_bv}, Points: {new_pts}, Owner: {new_owner}")

    with t_new:
        st.markdown("#### Create a New Switchgear Backlog Item (Test Live)")
        with st.form("new_job_form"):
            nc1, nc2 = st.columns(2)
            n_id = nc1.text_input("Job ID", value=f"MCM-260{len(st.session_state.backlog_items) + 1}")
            n_cust = nc2.text_input("Customer / Segment", value="Tier-1 Hyperscale Data Center")
            n_title = st.text_input("Switchgear Lineup Description", value="2000A Low-Voltage Drawout Switchboard (UL 891)")
            nc3, nc4, nc5 = st.columns(3)
            n_bv = nc3.slider("Business Value", 10, 100, 88)
            n_pts = nc4.selectbox("Story Points", [1, 2, 3, 5, 8, 13], index=3)
            n_owner = nc5.selectbox("Assign Engineer", [e["name"] for e in st.session_state.engineers] + ["Unassigned (Backlog)"])
            n_smart_s = st.text_input("SMART Specific Deliverable", value="Draft 1-line & 3-line schematics using verified Master Symbol Library blocks.")
            n_smart_m = st.text_input("SMART Measurable Gate", value="Pass 12-point Peer QC check & auto-export breaker BOM to ERP.")
            submitted = st.form_submit_button("➕ Add to Sprint Backlog", type="primary")
            if submitted and n_title.strip():
                st.session_state.backlog_items.append({
                    "id": n_id.strip(),
                    "title": n_title.strip(),
                    "customer": n_cust.strip(),
                    "business_value": n_bv,
                    "story_points": n_pts,
                    "est_hours": n_pts * 3,
                    "owner": n_owner,
                    "stage": STAGES[0],
                    "erp_synced": False,
                    "library_compliant": True,
                    "blocker": "",
                    "smart": {
                        "S": n_smart_s,
                        "M": n_smart_m,
                        "A": f"{n_pts} pts ({n_pts * 3} hrs) scoped within sprint capacity.",
                        "R": "Leverages external symbol library for Enoch Q2 fabrication.",
                        "T": "End of Current Sprint",
                    },
                })
                st.session_state.demo_dirty = True
                st.success(f"Added {n_id} to backlog! View it immediately on the Visual Scrum Board tab.")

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
# VIEW 4: DESIGN ENGINEER (QR STANDUP & SMART GOAL BOARD)
# =========================================================
elif selected_key == "engineer":
    render_view_guide(
        title="Design Engineer 30-Second Daily Standup & Visual Card Board",
        purpose="Lets designers drag or advance cards across Scrum columns in seconds, check SMART deliverables, and request missing symbols from MCM's $50K/yr external library team.",
        steps=[
            ("Step 1 — QR Check-In", "Select your name below to verify your sprint hour load (WIP limit) and filter to your cards or view the full team board."),
            ("Step 2 — Drag or Advance Cards", "Drag your switchgear card to the next Scrum column (or click 'Next ▶') as work progresses from Contract Review to Fabrication Release."),
            ("Step 3 — Flag Blockers or Request Symbols", "Use the Blocker bar below to alert your manager to missing customer specs, or dispatch a symbol request to the $50K/yr external library vendor."),
        ],
    )

    render_video_guide("🎬 Watch Quick Video Guide: How to Use the Design Engineer View", "engineer_walkthrough.mp4")

    c_login, c_filter, c_qr = st.columns([1.6, 1.3, 0.8])
    with c_login:
        active_eng = st.selectbox(
            "Step 1 — Quick QR Standup Check-In (Tap Your Name):",
            [e["name"] for e in st.session_state.engineers],
        )
        eng_profile = next(e for e in st.session_state.engineers if e["name"] == active_eng)
        st.progress(
            eng_profile["assigned_hrs"] / eng_profile["capacity_hrs"],
            text=f"Sprint Capacity: {eng_profile['assigned_hrs']} / {eng_profile['capacity_hrs']} hrs allocated",
        )
    with c_filter:
        board_scope = st.radio(
            "Board View Scope:",
            ["All Team Cards (See Everyone)", "Only My Assigned Cards"],
            index=0,
        )
    with c_qr:
        st.caption("Standup QR (`?view=engineer`)")
        st.image(make_qr_bytes(f"{st.session_state.base_app_url.rstrip('/')}/?view=engineer"), width=105)

    st.divider()
    st.markdown("#### Step 2 — Visual Sprint Card Board (Drag Cards or Click ◀ / ▶ to Move Stages)")
    render_visual_kanban_board(
        board_key="eng_board",
        filter_owner="All Designers" if board_scope.startswith("All") else active_eng,
    )

    st.divider()
    c_blk, c_sym = st.columns(2, gap="large")
    with c_blk:
        st.markdown("#### Step 3A — Flag or Clear a Card Impediment / Blocker")
        blk_titles = [f"{i['id']}: {i['title']}" for i in st.session_state.backlog_items]
        blk_idx = st.selectbox("Select Card:", range(len(blk_titles)), format_func=lambda x: blk_titles[x], key="eng_blk_sel")
        curr_blk = st.session_state.backlog_items[blk_idx]["blocker"]
        new_blk = st.text_input("Blocker / RFI Description (leave blank to mark On Track):", value=curr_blk, placeholder="e.g., Waiting on utility CT ratio approval")
        if st.button("🚨 Save Blocker Status", use_container_width=True):
            st.session_state.backlog_items[blk_idx]["blocker"] = new_blk.strip()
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
        title="Cross-Department Alignment & Live Visual Pipeline (Sales, Mechanical & Shop Floor)",
        purpose="Gives Sales, Mechanical Engineering, Purchasing, and Shop-Floor leads a shared visual card board so handoffs happen cleanly before fabrication.",
        steps=[
            ("Gate 1 — Sales Input", "Verify that single-line diagrams, kAIC fault ratings, and NEMA footprints are locked before a job enters the engineering sprint."),
            ("Gate 2 — Mechanical Sync", "Confirm copper busbar phase clearances and 2D/3D Master Library footprints with Mechanical Engineering prior to sheet-metal release."),
            ("Gate 3 — Visual Handoff Board", "Inspect the live 6-stage visual board below to see which lineups are approaching Long-Lead BOM Release or Fabrication Release."),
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
    st.markdown("#### Live Cross-Department Visual Card Board")
    render_visual_kanban_board(board_key="cross_board")

# =========================================================
# VIEW 6: FIRST 90-DAY 'NO-SHOCK' ROLLOUT PLAN
# =========================================================
elif selected_key == "rollout_90":
    render_view_guide(
        title="First 90-Day 'No-Shock' Implementation Roadmap",
        purpose="Maximizes ROI on MCM's $50K/yr external library retainer and earns engineer buy-in by fixing daily friction first before introducing sprint metrics.",
        steps=[
            ("Days 1–30", "Centralize symbol requests to the $50K/yr external vendor (eliminating duplicate tickets), lock a shared library path, and baseline cycle times."),
            ("Days 31–60", "Launch 10-minute QR standups, SMART sprint commitments, automated library-to-ERP Gate 1 BOM exports, and Peer QC checklists."),
            ("Days 61–90", "Deliver predictable sprint velocity forecasts to Sales & Operations, pair engineers for cross-training, and connect BI reporting."),
        ],
    )

    p1, p2, p3 = st.columns(3, gap="medium")
    with p1:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 1–30: External Library SLA & Friction Removal")
        st.markdown("""
        * **Zero Process Shock:** Keep active deliveries moving without disrupting engineers with heavy meetings.
        * **Govern the $50K/Yr External Library Team:** Route all symbol requests through a single deduplicated queue, pre-batch new parts during Contract Review, and enforce a 48-hr vendor SLA.
        * **Visual Workflow Mapping:** Map all active LV/MV jobs onto the 6-stage switchgear card board to expose hidden bottlenecks.
        * **Baseline Cycle Times:** Measure true days spent in Submittal Drafting, Customer Approval, and ERP BOM release.
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with p2:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 31–60: Cadence & Library-to-ERP Gates")
        st.markdown("""
        * **10-Minute QR Daily Standups:** Fast, focused check-ins centered on moving cards and clearing blockers—not micromanagement.
        * **SMART Sprint Commitments:** Break multi-week switchgear lineups into clear 1- or 2-week SMART milestones.
        * **ERP Gate 1 (Automated Library BOMs):** Enforce eBOM extraction directly from verified external-library blocks into ERP for long-lead breakers and relays.
        * **Peer QC Checklists:** Launch standardized schematic & Kirk-key interlock peer reviews before fabrication release.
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