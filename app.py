# =========================================================
# VIEW 4: DESIGN ENGINEER (QR STANDUP & SMART GOAL BOARD)
# =========================================================
elif selected_key == "engineer":
    render_view_guide(
        title="Design Engineer 30-Second Daily Standup & SMART Sprint Workflow",
        purpose="Eliminates status-meeting overhead so engineers stay focused on schematics while making deliverables, deadlines, and roadblocks unmistakable.",
        steps=[
            ("Step 1 — QR Check-In", "Select your name below to verify your sprint hour load (WIP limit) and filter your active switchgear lineups."),
            ("Step 2 — Verify SMART Criteria", "Expand 'View SMART Sprint Goal Criteria' on any card to confirm exact deliverables (Specific), Peer QC gates (Measurable), and sprint due dates (Time-Bound)."),
            ("Step 3 — Advance Stage or Flag Blocker", "Use the 'Scrum Stage' dropdown on the right to move work toward Fabrication Release, or type an impediment in 'Flag Blocker / RFI' to alert your manager immediately."),
            ("Step 4 — Request Better Tools", "Open the bottom drawer anytime to log missing CAD blocks, template needs, or workstation improvements."),
        ],
    )

    with st.expander("🎬 Watch Quick Video Guide: How to Use the Design Engineer View", expanded=False):
        try:
            st.video("engineer_walkthrough.mp4")
        except Exception:
            st.info("Upload `engineer_walkthrough.mp4` to the root folder of your GitHub repo to enable video playback here.")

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
                    st.markdown('<span class="ready-badge">✅ On Track — No Impediments</span>', unsafe_allow_html=True)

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

    with st.expander("🛠️ Step 4 — Request a Tool, CAD Template, or Environment Improvement"):
        col_f1, col_f2 = st.columns([1, 2])
        f_cat = col_f1.selectbox("Category:", ["CAD Library / Automation", "ERP / BOM Sync", "Sales Spec Clarity", "Workstation / Hardware"])
        f_txt = col_f2.text_input("What would help you move faster?", placeholder="e.g., Auto-export terminal block schedule to CSV")
        if st.button("Submit Improvement Request"):
            if f_txt.strip():
                st.session_state.friction_logs.insert(0, {
                    "date": "Just Now",
                    "engineer": active_eng.split(" (")[0],
                    "category": f_cat,
                    "issue": f_txt.strip(),
                    "status": "New — Manager Review",
                })
                st.session_state.demo_dirty = True
                st.success("Logged directly to Wes's Manager Enablement Queue!")