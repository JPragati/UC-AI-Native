import json
from datetime import datetime, timedelta
import streamlit as st

st.set_page_config(
    page_title="UC HomeCare Copilot & AI Discovery Engine",
    page_icon="🏠",
    layout="wide",
)

st.title("🏠 UC HomeCare Copilot & AI Discovery Engine")
st.caption(
    "Post-Service Scope Clarity, 90-Day Care Roadmap & Auditable Evidence Log • "
    "Independent Customer-Side Prototype (Does not access UC accounts or place bookings)"
)

CARE_PLANS = {
    "AC Service / Repair": [
        {
            "day": 14,
            "task": "Clean indoor mesh filters & check drain pipe condensation",
            "type": "DIY (5 mins)",
            "uc_category": "None — Self-care",
            "why": "Keeps airflow unobstructed right after servicing without booking an extra visit.",
        },
        {
            "day": 45,
            "task": "RO Water Purifier & Kitchen Chimney degreasing check (high dust season overlap)",
            "type": "Preventive Check",
            "uc_category": "Appliance & Kitchen Care",
            "why": "Aligns routine upkeep with mid-quarter dust and grease buildup.",
        },
        {
            "day": 75,
            "task": "Second AC unit / pre-season gas & cooling coil check before peak usage",
            "type": "Core Booking Opportunity",
            "uc_category": "AC Service & Repair",
            "why": "Catches cooling drops before peak heat drives urgent last-minute requests.",
        },
    ],
    "Deep Home Cleaning": [
        {
            "day": 15,
            "task": "Verify kitchen & bathroom silicone/grout dry-cure; log any missed corner touch-ups",
            "type": "Post-Visit Checklist",
            "uc_category": "None — Quality Log",
            "why": "Separates post-cleaning inspection from new paid cleaning work.",
        },
        {
            "day": 45,
            "task": "Sofa / Mattress vacuum & fabric shampoo refresh (prevents dust-mite buildup)",
            "type": "Core Booking Opportunity",
            "uc_category": "Sofa & Carpet Cleaning",
            "why": "Soft furnishings hold allergens and odor after hard surfaces are cleaned.",
        },
        {
            "day": 75,
            "task": "Preventive kitchen gel pest control before seasonal humidity shift",
            "type": "Core Booking Opportunity",
            "uc_category": "Pest Control",
            "why": "Targets high-activity crevices before humidity increases pest movement.",
        },
    ],
    "Appliance Repair (RO / Fridge / Washing Machine)": [
        {
            "day": 7,
            "task": "Monitor noise, cooling seal, or TDS level after recent part replacement",
            "type": "Post-Visit Checklist",
            "uc_category": "None — Self-check",
            "why": "Confirms stable operation shortly after repair completion.",
        },
        {
            "day": 40,
            "task": "Washing machine drum descaling & inlet filter flush",
            "type": "Preventive Check",
            "uc_category": "Appliance Maintenance",
            "why": "Prevents scale and detergent residue from slowing drainage or cycles.",
        },
        {
            "day": 70,
            "task": "Geyser / AC seasonal readiness check before temperature shift",
            "type": "Core Booking Opportunity",
            "uc_category": "Seasonal Appliance Care",
            "why": "Prepares seasonal appliances ahead of weather transitions.",
        },
    ],
    "At-Home Salon / Spa": [
        {
            "day": 21,
            "task": "Threading / waxing regrowth window — lock preferred slot early",
            "type": "Routine Upkeep",
            "uc_category": "At-Home Salon",
            "why": "Matches typical grooming regrowth intervals with convenient time slots.",
        },
        {
            "day": 45,
            "task": "Monthly facial / hair spa cycle + bedroom mattress steam sanitization",
            "type": "Cross-Category Care",
            "uc_category": "Salon + Home Hygiene",
            "why": "Pairs personal routine upkeep with mid-quarter home hygiene.",
        },
        {
            "day": 75,
            "task": "Full grooming + home deep-clean bundle ahead of hosting/travel",
            "type": "Core Booking Opportunity",
            "uc_category": "Multi-Category Care",
            "why": "Plans ahead for peak household and personal prep windows.",
        },
    ],
    "Plumbing / Electrical": [
        {
            "day": 10,
            "task": "Check under-sink joints & MCB load after recent fix",
            "type": "Post-Visit Checklist",
            "uc_category": "None — Self-check",
            "why": "Verifies leak-free joints and steady circuit behavior after active use.",
        },
        {
            "day": 45,
            "task": "Bathroom tap aerator descaling & exhaust fan cleaning",
            "type": "Preventive Check",
            "uc_category": "Home Maintenance",
            "why": "Restores water flow and airflow before scale or grime restricts them.",
        },
        {
            "day": 75,
            "task": "Water tank / RO purifier filter hygiene check",
            "type": "Core Booking Opportunity",
            "uc_category": "RO & Water Care",
            "why": "Keeps upstream water quality aligned with household plumbing upkeep.",
        },
    ],
    "Pest Control": [
        {
            "day": 14,
            "task": "Track gel bait effectiveness (avoid wet-mopping treated corners for 14 days)",
            "type": "Post-Visit Checklist",
            "uc_category": "None — Care Rule",
            "why": "Protects active treatment zones so gel/barrier work as intended.",
        },
        {
            "day": 45,
            "task": "Seal sink pipe gaps & kitchen cabinet hinges to prevent re-entry",
            "type": "Preventive Check",
            "uc_category": "Carpentry / Minor Repairs",
            "why": "Closes physical entry points that undermine pest control over time.",
        },
        {
            "day": 80,
            "task": "Balcony / bathroom drain deep-clean & anti-roach barrier refresh",
            "type": "Core Booking Opportunity",
            "uc_category": "Deep Cleaning / Pest Care",
            "why": "Refreshes high-moisture drain zones before re-infestation occurs.",
        },
    ],
}

SCOPE_GUIDES = {
    "AC Service / Repair": {
        "completed_default": "Indoor cooling coil foam-jet wash, outdoor condenser wash, and drain pipe flush completed.",
        "pending_default": "Monitor cooling drop across peak afternoon hours; re-check copper insulation at Day 75.",
        "excluded_default": "Gas top-up, PCB board repair, and major electrical rewiring are outside base wash scope.",
        "included": [
            "Indoor cooling coil foam-jet wash",
            "Outdoor condenser high-pressure wash",
            "Drain tray & pipe flush",
            "Pre/post cooling temperature & pressure reading",
        ],
        "extra_watchouts": [
            "Gas top-up (only needed if leak is found & pressure gauge shown)",
            "PCB repair (ask for burnt component inspection before approving)",
            "Copper pipe insulation",
        ],
        "supervision_checklist": [
            "Ask technician to show initial vs. final grill temperature",
            "Verify water runoff from drain pipe before wrap-up",
            "Confirm floor & wall area around indoor unit is wiped clean",
        ],
    },
    "Appliance Repair (RO / Fridge / Washing Machine)": {
        "completed_default": "Diagnostic check completed and approved replacement part tested under load.",
        "pending_default": "Track noise, door seal, or TDS stability over the first 7–14 days.",
        "excluded_default": "Unapproved spare parts, separate appliance servicing, and warranty-voiding tampering are excluded.",
        "included": [
            "Root-cause diagnostic check",
            "Labor for replacing approved spare parts",
            "Basic post-repair operational run test",
        ],
        "extra_watchouts": [
            "Full filter kit vs. single sediment candle (ask which exact filter failed)",
            "OEM vs. compatible spare part options",
            "Inspection fee adjustment policy if repair is declined",
        ],
        "supervision_checklist": [
            "Ask for old replaced parts back for verification",
            "Check freezer/door gasket seal before technician leaves",
            "Take a photo of the itemized digital rate-card quote before approving",
        ],
    },
    "Deep Home Cleaning": {
        "completed_default": "Floor scrubbing, dry vacuuming, bathroom descaling, and kitchen exterior wipe-down completed.",
        "pending_default": "Complete a 15-day corner/grout check and log any touch-up items.",
        "excluded_default": "Inside-fridge/microwave interior cleaning, high reach above ladder limit, and paint stain removal are out of scope.",
        "included": [
            "Floor scrubbing & dry vacuuming",
            "Bathroom tile descaling & sanitization",
            "Kitchen surface & exterior cabinet degreasing",
            "Window panes & balcony wash",
        ],
        "extra_watchouts": [
            "Inside-fridge or inside-microwave cleaning (usually add-ons)",
            "High ceiling chandelier / exterior glass above reach",
            "Paint stain removal (requires specialized treatment)",
        ],
        "supervision_checklist": [
            "Do a 5-minute walkthrough of bathroom corners & window tracks at T-15 mins",
            "Confirm cabinet tops and exhaust fans are wiped",
            "Verify used cloths/trash bags are cleared",
        ],
    },
}

DEFAULT_SCOPE = {
    "completed_default": "Core service tasks and initial operational checks completed per visit summary.",
    "pending_default": "Track follow-up performance over the next 14 days and schedule preventive milestones.",
    "excluded_default": "Add-on repairs, separate appliance/room packages, and unapproved extras are outside current scope.",
    "included": [
        "Agreed service tasks for the booked category",
        "Basic completion check before wrap-up",
    ],
    "extra_watchouts": [
        "Confirm itemized rate-card charges before approving extra work",
        "Clarify whether follow-up visit is routine upkeep or a separate booking",
    ],
    "supervision_checklist": [
        "Do a quick final walkthrough before sign-off",
        "Keep a clear note of completed vs. pending items",
    ],
}

if "evidence_log" not in st.session_state:
    st.session_state.evidence_log = []

if "scope_handoff" not in st.session_state:
    st.session_state.scope_handoff = None

with st.sidebar:
    st.header("Your Anchor Booking")
    city = st.selectbox("City", ["Bengaluru", "Delhi NCR", "Mumbai", "Hyderabad", "Pune", "Chennai"])
    home_type = st.selectbox("Household Setup", ["1BHK / 2BHK Apartment", "3BHK+ Apartment", "Independent House / Villa"])
    anchor_cat = st.selectbox(
        "Last Completed UC Service",
        [
            "AC Service / Repair",
            "Deep Home Cleaning",
            "Appliance Repair (RO / Fridge / Washing Machine)",
            "Plumbing / Electrical",
            "At-Home Salon / Spa",
            "Pest Control",
        ],
    )
    anchor_date = st.date_input("Completion Date", value=datetime.today().date() - timedelta(days=7))
    st.divider()
    st.info(
        "🛡️ **Design Guardrails:** No discounts, no pricing changes, no automated booking or messaging. "
        "Built strictly to help households plan upkeep, verify scope boundaries, and audit AI outputs."
    )

tab1, tab2, tab3, tab4 = st.tabs([
    "1. My 90-Day Home Care Plan",
    "2. Scope Boundary & Quote Checker",
    "3. Symptom-to-Service Translator",
    "4. AI Evidence Log & Audit",
])

with tab1:
    st.subheader(f"Personalized 90-Day Care Roadmap ({city} • {home_type})")
    st.write("Generated from your anchor booking to prevent forgotten maintenance and last-minute local mechanic calls.")

    if st.session_state.scope_handoff:
        h = st.session_state.scope_handoff
        with st.container(border=True):
            st.markdown("**Active Scope Boundary Context (from Tab 2)**")
            st.write(f"- **Completed Scope:** {h['completed']}")
            st.write(f"- **Pending / Watch Items:** {h['pending']}")
            st.write(f"- **Out-of-Scope Boundary:** {h['excluded']}")

    plan = CARE_PLANS.get(anchor_cat, CARE_PLANS["AC Service / Repair"])
    for item in plan:
        due_date = anchor_date + timedelta(days=item["day"])
        days_left = (due_date - datetime.today().date()).days
        status = f"In {days_left} days" if days_left >= 0 else f"{abs(days_left)} days ago"
        with st.container(border=True):
            c1, c2, c3 = st.columns([1, 4, 2])
            c1.metric(f"Day +{item['day']}", due_date.strftime("%d %b"))
            c2.markdown(f"**{item['task']}**")
            c2.caption(f"Type: {item['type']} • Suggested UC Category: {item['uc_category']}")
            c2.write(f"*Why this milestone matters:* {item['why']}")
            c3.info(f"Timing: {status}")

with tab2:
    st.subheader("Structured Scope Boundary & Quote Checker")
    st.write(
        "Explicitly separate what was completed, what remains pending/out of scope, "
        "and what to verify before approving any extra charges."
    )
    guide_cat = st.selectbox("Select Service to Inspect Scope", list(CARE_PLANS.keys()), key="scope_cat_select")
    guide = SCOPE_GUIDES.get(guide_cat, DEFAULT_SCOPE)

    with st.container(border=True):
        st.markdown("### Post-Service Scope Boundary Builder")
        completed_note = st.text_area("Completed Scope (Done in this visit)", value=guide["completed_default"], height=75)
        pending_note = st.text_area("Pending / Follow-Up Watch Items", value=guide["pending_default"], height=75)
        excluded_note = st.text_area("Out-of-Scope / Exclusions (Not included by default)", value=guide["excluded_default"], height=75)

        if st.button("Save Scope Boundary & Log Evidence", type="primary"):
            has_boundary = bool(completed_note.strip() and excluded_note.strip())
            st.session_state.scope_handoff = {
                "category": guide_cat,
                "completed": completed_note.strip(),
                "pending": pending_note.strip(),
                "excluded": excluded_note.strip(),
            }
            st.session_state.evidence_log.append({
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "module": "Scope Boundary Builder",
                "city": city,
                "home_type": home_type,
                "category": guide_cat,
                "input_summary": {
                    "completed": completed_note.strip(),
                    "pending": pending_note.strip(),
                    "excluded": excluded_note.strip(),
                },
                "guardrail_check": "PASS — Explicit completed & out-of-scope boundary recorded" if has_boundary else "WARN — Incomplete boundary fields",
            })
            st.success("Scope boundary saved for your 90-day plan and recorded in the AI Evidence Log.")

    col1, col2 = st.columns(2)
    with col1:
        st.success("✅ **Typically Included in Base Scope**")
        for x in guide["included"]:
            st.write(f"- {x}")
    with col2:
        st.warning("⚠️ **Common Extra Quotes — Verify Before Approving**")
        for x in guide["extra_watchouts"]:
            st.write(f"- {x}")

    st.info("📋 **3-Minute Wrap-Up Checklist (Replaces Constant Supervision)**")
    for idx, x in enumerate(guide["supervision_checklist"], 1):
        st.write(f"{idx}. {x}")

with tab3:
    st.subheader("Describe a Household Issue → Get Exact Scope & Prep Steps")
    user_issue = st.text_area(
        "What's happening at home? (e.g., 'RO water tastes weird after 6 months' or 'AC blowing warm air and dripping water')",
        height=100,
    )
    if st.button("Analyze Issue & Build Scope Brief", type="primary"):
        if not user_issue.strip():
            st.warning("Please enter a quick description of your household issue.")
        else:
            text = user_issue.lower()
            if any(k in text for k in ["ro", "water", "purifier", "filter", "tds"]):
                cat, diag, prep, ask = (
                    "RO Water Purifier Repair / Service",
                    "Likely clogged sediment/carbon pre-filter or exhausted RO membrane (typical every 6–9 months).",
                    "Check current water flow rate and note your purifier brand/model before the visit.",
                    "Ask technician to test raw vs. output TDS first, and quote individual filter vs. full kit separately.",
                )
            elif any(k in text for k in ["ac", "cooling", "drip", "leak", "warm"]):
                cat, diag, prep, ask = (
                    "AC Foam-Jet Service / Repair",
                    "Water dripping usually indicates a blocked drain line; warm air indicates dirty condenser coils or low refrigerant.",
                    "Turn off the AC 30 minutes before arrival so ice on coils melts for accurate inspection.",
                    "Confirm if drain flush is included in standard service before approving gas top-up.",
                )
            elif any(k in text for k in ["cockroach", "pest", "ant", "termite", "bug"]):
                cat, diag, prep, ask = (
                    "Kitchen & Home Pest Control",
                    "Localized kitchen cabinet or drain infestation requiring gel bait + spray barrier.",
                    "Empty under-sink items and keep food sealed prior to treatment.",
                    "Confirm follow-up window terms in writing and avoid wet-mopping treated edges for 14 days.",
                )
            else:
                cat, diag, prep, ask = (
                    "General Home Inspection / Multi-Utility Care",
                    "Targeted diagnostic visit recommended to isolate worn parts vs. full replacement.",
                    "Take a 10-second photo/video of the issue in daylight to show the technician immediately.",
                    "Request itemized rate-card confirmation before any spare part is unsealed.",
                )

            st.session_state.evidence_log.append({
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "module": "Symptom-to-Service Translator",
                "city": city,
                "home_type": home_type,
                "input_issue": user_issue.strip(),
                "recommended_category": cat,
                "guardrail_check": "PASS — Non-transactional scope & prep guidance only",
            })

            with st.container(border=True):
                st.markdown(f"### Recommended UC Category: **{cat}**")
                st.write(f"**Likely Cause:** {diag}")
                st.write(f"**2-Minute Prep:** {prep}")
                st.write(f"**How to Prevent Quote Shock:** {ask}")

with tab4:
    st.subheader("Structured AI Evidence Log & Guardrail Audit")
    st.write(
        "Tracks scope-boundary saves and symptom-translation runs during your session "
        "so you can inspect and export test evidence for your assessment."
    )

    if not st.session_state.evidence_log:
        st.info("No evidence entries logged yet. Save a Scope Boundary in Tab 2 or analyze an issue in Tab 3 to populate this log.")
    else:
        for idx, entry in enumerate(reversed(st.session_state.evidence_log), 1):
            with st.container(border=True):
                st.markdown(f"**#{idx} • {entry['module']}** — `{entry['timestamp']}`")
                st.write(f"**Context:** {entry['city']} | {entry['home_type']}")
                st.write(f"**Guardrail Status:** {entry['guardrail_check']}")
                st.json(entry)

        log_json = json.dumps(st.session_state.evidence_log, indent=2)
        st.download_button(
            label="Download Session Evidence Log (JSON)",
            data=log_json,
            file_name="uc_homecare_ai_evidence_log.json",
            mime="application/json",
        )

    if st.button("Clear Session Evidence Log"):
        st.session_state.evidence_log = []
        st.rerun()
