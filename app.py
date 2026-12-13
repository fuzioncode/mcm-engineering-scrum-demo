import copy
import io
import os
from datetime import datetime
import pandas as pd
import qrcode
import streamlit as st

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
        padding: 3px 10px;
        border-radius: 12px;
        font-weight: 700;
        font-size: 0.8rem;
    }
    .ready-badge {
        display: inline-block;
        background-color: #dcfce7 !important;
        color: #166534 !important;
        border: 1px solid #86efac;
        padding: 3px 10px;
        border-radius: 12px;
        font-weight: 700;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# HELPER: QR CODE GENERATOR & GUIDANCE CALLOUTS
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
        "owner": "Unassigned (Backlog)",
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
        purpose="Connects MCM's $50K/yr external symbol library team, Design Engineering sprints, and ERP BOM releases through role-specific QR workflows.",
        steps=[
            ("Step 1 — Scan", "Point a phone camera at the Master QR Code on the left (or any Role QR Code on the right) to launch that perspective on mobile."),
            ("Step 2 — Test Live", "Move a switchgear project forward in the Design Engineer view, dispatch an external symbol request, or simulate an ERP BOM sync in the COO view."),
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
            "**Live Sync:** Changes made in the Design Engineer view (moving cards, flagging symbol requests or blockers) "
            "immediately reflect in the Executive and Manager dashboards."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_roles:
        r1, r2 = st.columns(2)
        role_cards = [
            ("coo", "🏢 Byron Black (COO / Executive)", "Track $50K/yr External Library ROI & SLA, Business Value velocity, and test validated eBOM-to-ERP staging."),
            ("manager", "🧭 Wes Johnson (Eng. Manager)", "Score Business Value, triage external symbol vendor requests (preventing duplicate tickets), and coach engineer skills."),
            ("engineer", "⚡ Design Engineer (Standup QR)", "15-second QR check-in: inspect SMART goals, advance Scrum stages, and request missing library symbols in 1 tap."),
            ("cross_team", "🤝 Sales, Mech & Shop Floor", "Verify Sales 'Definition of Ready' gates, Mechanical busbar clearances, and shop-floor RFI feedback loops."),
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
            ("Step 1 — Review ROI & SLA", "Check the executive strip for $50K/yr External Library ROI (eng hrs saved & vendor turnaround SLA), ERP Gate 1 BOM readiness, and Peer QC pass rate."),
            ("Step 2 — Test ERP Sync", "Select your target ERP, pick a switchgear lineup, and click 'Simulate ERP Staging Sync' to verify that external-library blocks pass cleanly into ERP."),
            ("Step 3 — Check Value Alignment", "Switch to 'Business Value vs. Engineering Effort' to confirm high-margin hyperscale and utility orders have top priority."),
        ],
    )

    open_blockers = sum(1 for i in st.session_state.backlog_items if i["blocker"].strip())
    synced_count = sum(1 for i in st.session_state.backlog_items if i["erp_synced"])
    total_pts = sum(i["story_points"] for i in st.session_state.backlog_items)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("$50K/Yr Library ROI", "~1,150 Eng Hrs Saved", "38-Hr Avg Vendor SLA")
    m2.metric("ERP BOM Gate Synced", f"{synced_count} / {len(st.session_state.backlog_items)}", "Auto-Extracted from Library")
    m3.metric("First-Pass Peer QC Rate", "91%", "-38% Shop-Floor RFIs")
    m4.metric("Active Sprint Scope", f"{total_pts} pts", f"{open_blockers} Blocker(s) Escalated")

    st.divider()
    tab_erp, tab_bv = st.tabs(["🔌 Live ERP Bridge & Library Gate", "📊 Business Value vs. Engineering Effort"])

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

# =========================================================
# VIEW 3: WES JOHNSON (ENGINEERING MANAGER & COACHING)
# =========================================================
elif selected_key == "manager":
    render_view_guide(
        title="Engineering Manager Command Center (Prioritization, External Library SLA & Coaching)",
        purpose="Governs MCM's $50K/yr external symbol team (eliminating duplicate requests and pre-batching symbols before sprints) while coaching internal engineers.",
        steps=[
            ("Step 1 — Score & Assign", "Use Tab 1 to set Business Value (1–100), Hardware Story Points, and assign or pair an engineer based on velocity and skill fit."),
            ("Step 2 — Add Backlog Work", "Use Tab 2 to create a new switchgear deliverable with SMART criteria and watch it appear immediately on the Engineer board."),
            ("Step 3 — Manage External Library Queue & Coach", "Use Tabs 3 & 4 to review engineer skill growth and triage symbol requests going to the $50K/yr external vendor."),
        ],
    )

    t_assign, t_new, t_skills, t_tools = st.tabs([
        "🎯 1. Assign Value & Engineer Fit",
        "➕ 2. Add Test Backlog Item",
        "📈 3. Competency Matrix & Coaching",
        "🛠️ 4. $50K/Yr External Library Queue & Friction",
    ])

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
            n_owner = nc5.selectbox("Assign Engineer", ["Unassigned (Backlog)"] + [e["name"] for e in st.session_state.engineers])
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
                st.success(f"Added {n_id} to backlog! Use 'Reset Demo to Default State' in the sidebar anytime to clear.")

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
        title="Design Engineer 30-Second Daily Standup & SMART Sprint Workflow",
        purpose="Keeps engineers focused on schematic architecture while offloading custom symbol creation to MCM's $50K/yr external library team.",
        steps=[
            ("Step 1 — QR Check-In", "Select your name below to verify your sprint hour load (WIP limit) and active switchgear lineups."),
            ("Step 2 — Verify SMART Criteria", "Expand 'View SMART Sprint Goal Criteria' on any card to confirm exact deliverables, Master Library compliance, and sprint due dates."),
            ("Step 3 — Advance Stage or Flag Blocker", "Use the 'Update Scrum Stage' dropdown to move work toward Fabrication Release, or flag a missing symbol/RFI to alert your manager immediately."),
            ("Step 4 — Request External Symbol / Tool", "Open the bottom drawer anytime to submit a symbol ticket to the external library team (with ERP SKU) instead of drawing it from scratch."),
        ],
    )

    with st.expander("🎬 Watch Quick Video Guide: How to Use the Design Engineer View", expanded=False):
        video_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "engineer_walkthrough.mp4")
        if os.path.exists(video_path):
            st.video(video_path)
        else:
            st.info(
                "Upload `engineer_walkthrough.mp4` into the root folder of your GitHub repository "
                "(right alongside `app.py`) to play the quick walkthrough video here."
            )

    c_login, c_qr = st.columns([2, 1])
    with c_login:
        active_eng = st.selectbox(
            "Step 1 — Quick QR Standup Check-In (Tap Your Name):",
            [e["name"] for e in st.session_state.engineers],
        )
        eng_profile = next(e for e in st.session_state.engineers if e["name"] == active_eng)
        st.progress(
            eng_profile["assigned_hrs"] / eng_profile["capacity_hrs"],
            text=f"Sprint Capacity: {eng_profile['assigned_hrs']} / {eng_profile['capacity_hrs']} hrs allocated (Healthy WIP Limit)",
        )
    with c_qr:
        st.caption("Standup Board QR (`?view=engineer`)")
        st.image(make_qr_bytes(f"{st.session_state.base_app_url.rstrip('/')}/?view=engineer"), width=110)

    st.divider()
    st.markdown("#### Step 2 & 3 — My Active Sprint Backlog & SMART Goals")

    for idx, item in enumerate(st.session_state.backlog_items):
        with st.container(border=True):
            top_l, top_r = st.columns([2.2, 1])
            with top_l:
                st.markdown(f"**{item['id']} — {item['title']}**")
                st.caption(f"Customer: {item['customer']} | Owner: {item['owner']} | Effort: {item['story_points']} pts ({item['est_hours']} hrs)")
                if item["blocker"]:
                    st.markdown(f'<span class="blocker-badge">🚨 BLOCKER: {item["blocker"]}</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="ready-badge">✅ On Track — Master Library Active</span>', unsafe_allow_html=True)

                with st.expander("📋 View SMART Sprint Goal Criteria", expanded=(idx == 0)):
                    s = item["smart"]
                    st.markdown(f"""
                    <div class="smart-box">
                        <div><strong>S (Specific):</strong> {s['S']}</div>
                        <div><strong>M (Measurable):</strong> {s['M']}</div>
                        <div><strong>A (Achievable):</strong> {s['A']}</div>
                        <div><strong>R (Relevant):</strong> {s['R']}</div>
                        <div><strong>T (Time-Bound):</strong> {s['T']}</div>
                    </div>
                    """, unsafe_allow_html=True)

            with top_r:
                curr_stage_idx = STAGES.index(item["stage"])
                updated_stage = st.selectbox(
                    "Update Scrum Stage:",
                    STAGES,
                    index=curr_stage_idx,
                    key=f"stage_{item['id']}",
                )
                if updated_stage != item["stage"]:
                    st.session_state.backlog_items[idx]["stage"] = updated_stage
                    st.session_state.demo_dirty = True
                    st.toast(f"Moved {item['id']} to {updated_stage}")

                new_blocker = st.text_input(
                    "Flag Blocker / RFI (optional):",
                    value=item["blocker"],
                    placeholder="e.g., Missing vendor cut sheet",
                    key=f"blk_{item['id']}",
                )
                if new_blocker != item["blocker"]:
                    st.session_state.backlog_items[idx]["blocker"] = new_blocker
                    st.session_state.demo_dirty = True
                    st.rerun()

    with st.expander("🛠️ Step 4 — Dispatch a Symbol Request to the $50K/Yr External Library Team or Log Tool Need"):
        col_f1, col_f2 = st.columns([1, 2])
        f_cat = col_f1.selectbox("Category:", ["$50K/yr External Library SLA", "ERP / BOM Sync", "Sales Spec Clarity", "Workstation / Hardware"])
        f_txt = col_f2.text_input("Component part number / symbol needed (don't draw from scratch!):", placeholder="e.g., LS ELECTRIC Metasol MC-150a contactor + 2NO/2NC block")
        if st.button("Submit Request"):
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
        title="Cross-Department Alignment (Sales, Mechanical, Purchasing & Shop Floor)",
        purpose="Stops incomplete quote handoffs, busbar clearance collisions, and repeat shop-floor RFIs before they disrupt Enoch manufacturing.",
        steps=[
            ("Gate 1 — Sales Input", "Verify that single-line diagrams, kAIC fault ratings, and NEMA footprints are locked before a job enters the engineering sprint."),
            ("Gate 2 — Mechanical Sync", "Confirm copper busbar phase clearances and 2D/3D Master Library footprints with Mechanical Engineering prior to sheet-metal release."),
            ("Gate 3 — Shop-Floor Loop", "Track fabrication RFIs back into the Peer QC checklist so every floor lesson prevents future drawing redlines."),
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
        * **Visual Workflow Mapping:** Map all active LV/MV jobs onto the 6-stage switchgear board to expose hidden bottlenecks.
        * **Baseline Cycle Times:** Measure true days spent in Submittal Drafting, Customer Approval, and ERP BOM release.
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with p2:
        st.markdown('<div class="role-card">', unsafe_allow_html=True)
        st.markdown("### Days 31–60: Cadence & Library-to-ERP Gates")
        st.markdown("""
        * **10-Minute QR Daily Standups:** Fast, focused check-ins centered on clearing blockers—not micromanagement.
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
        * **Automated ERP / BI Integration:** Connect validated engineering BOMs, external vendor ROI metrics, and cycle-time KPIs into executive dashboards.
        """)
        st.markdown("</div>", unsafe_allow_html=True)