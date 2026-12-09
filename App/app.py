"""
Student-Voice Web Application (Streamlit)
DIRISA Student Datathon Challenge 2026 | Team OptiMinds | Sol Plaatje University
Clean SaaS-grade multi-page architecture:
  - Overview (National Higher Education Stability & Risk Overview + Portal Entry)
  - Student Portal (Submit Query/Petition, Live Hybrid Triage, Contest & Track)
  - SRC & Handler Queue (Prioritized Queue, External NSFAS/DHET Routing, Monitoring Log)
  - Management Dashboard (6-Driver Early-Warning Scorecard + Core Sasria Resilience Hub)
  - Learn Hub & Platform Reviews (Education Pillar, Escalation Ladder, Verified Cost Evidence)
"""

from datetime import datetime
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parent
for p in (str(APP_DIR), str(REPO_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import engine  # noqa: E402
from Monitoring import monitoring_utils  # noqa: E402


st.set_page_config(
    page_title="Student Voice | Higher Education Stability & Risk Platform",
    page_icon="SV",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# GLOBAL DESIGN SYSTEM CSS (CLEAN LIGHT EXECUTIVE THEME)
# ==============================================================================
st.markdown(
    """
    <style>
    /* Soft off-white canvas & crisp typography */
    .stApp {
        background-color: #F7F9FC;
        color: #111827;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    /* Full-width stretch + generous top padding so Streamlit Cloud toolbar never clips our header */
    .block-container {
        max-width: 100% !important;
        padding-top: 3.4rem !important;
        padding-left: 2.2rem !important;
        padding-right: 2.2rem !important;
        padding-bottom: 1.6rem !important;
    }
    header[data-testid="stHeader"] {
        background: rgba(247, 249, 252, 0.85);
        backdrop-filter: blur(6px);
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Force readable high-contrast secondary buttons across Streamlit themes */
    div[data-testid="stButton"] > button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #CBD5E1 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stButton"] > button[kind="secondary"]:hover {
        background-color: #F1F5F9 !important;
        border-color: #94A3B8 !important;
    }
    div[data-testid="stButton"] > button[kind="primary"] {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border: 1px solid #1D4ED8 !important;
        font-weight: 600 !important;
    }

    .sv-card {
        background: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .sv-kpi-card {
        background: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 1.05rem 1.2rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    .sv-kpi-val {
        font-size: 1.85rem;
        font-weight: 800;
        color: #2563EB;
        line-height: 1.15;
        margin-bottom: 0.2rem;
    }
    .sv-kpi-title {
        font-size: 0.96rem;
        font-weight: 700;
        color: #111827;
        margin-bottom: 0.25rem;
    }
    .sv-kpi-desc {
        font-size: 0.84rem;
        color: #4B5563;
        line-height: 1.4;
    }
    .sv-pill-live {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 999px;
        padding: 0.42rem 0.9rem;
        font-size: 0.82rem;
        font-weight: 600;
        color: #1E293B;
        white-space: nowrap;
    }
    .sv-dot-green {
        width: 8px; height: 8px; border-radius: 50%;
        background-color: #10B981; display: inline-block;
    }
    .sv-blue-btn {
        display: inline-block;
        max-width: 100%;
        box-sizing: border-box;
        background-color: #2563EB;
        color: #FFFFFF !important;
        text-decoration: none !important;
        font-weight: 600;
        font-size: 0.86rem;
        padding: 0.62rem 1.05rem;
        border-radius: 8px;
        border: 1px solid #1D4ED8;
        box-shadow: 0 1px 2px rgba(37, 99, 235, 0.25);
        text-align: center;
        white-space: normal;
        line-height: 1.3;
    }
    .sv-blue-btn:hover {
        background-color: #1D4ED8;
    }
    .sv-disclosure {
        background-color: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 4px solid #D97706;
        border-radius: 8px;
        padding: 0.85rem 1.1rem;
        font-size: 0.84rem;
        color: #78350F;
        line-height: 1.45;
        margin-top: 0.9rem;
    }
    .sv-firewall {
        background-color: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-left: 4px solid #2563EB;
        border-radius: 8px;
        padding: 0.85rem 1.05rem;
        font-size: 0.86rem;
        color: #1E3A8A;
        margin-bottom: 1rem;
    }
    .sv-footer {
        text-align: center;
        font-size: 0.78rem;
        color: #64748B;
        margin-top: 1.1rem;
        padding-top: 0.75rem;
        border-top: 1px solid #E5E7EB;
    }
    .tier-badge {
        display: inline-block; padding: 0.22rem 0.65rem; border-radius: 6px;
        font-weight: 700; font-size: 0.84rem; color: white;
    }
    .tier-Low {background-color: #0D9488;}
    .tier-Medium {background-color: #D97706;}
    .tier-High {background-color: #DC2626;}
    .sv-receipt {
        background: #F0FDF4;
        border: 1px solid #86EFAC;
        border-left: 5px solid #16A34A;
        border-radius: 12px;
        padding: 1.05rem 1.25rem;
        margin-bottom: 1rem;
        color: #14532D;
    }
    .sv-pilot-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #EFF6FF;
        color: #1E40AF;
        border: 1px solid #BFDBFE;
        border-radius: 999px;
        padding: 0.25rem 0.78rem;
        font-size: 0.80rem;
        font-weight: 600;
        margin-bottom: 0.55rem;
    }
    .sv-review-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.65rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_cached_artifacts():
    return engine.load_artifacts()


artifacts = get_cached_artifacts()
if "tickets_df" not in st.session_state:
    st.session_state["tickets_df"] = engine.load_tickets(artifacts)
if "reviews_df" not in st.session_state:
    st.session_state["reviews_df"] = engine.load_reviews()
if "onboarded_df" not in st.session_state:
    st.session_state["onboarded_df"] = engine.load_signed_up_institutions(artifacts)
if "admin_user" not in st.session_state:
    st.session_state["admin_user"] = None
if "ew_overrides" not in st.session_state:
    st.session_state["ew_overrides"] = {}
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Overview"
if "last_submitted_receipt" not in st.session_state:
    st.session_state["last_submitted_receipt"] = None
if "last_student_action" not in st.session_state:
    st.session_state["last_student_action"] = None
if "last_src_action" not in st.session_state:
    st.session_state["last_src_action"] = None
if "last_mgmt_action" not in st.session_state:
    st.session_state["last_mgmt_action"] = None
if "last_review_action" not in st.session_state:
    st.session_state["last_review_action"] = None
if "last_review_mailto" not in st.session_state:
    st.session_state["last_review_mailto"] = None
if "last_admin_action" not in st.session_state:
    st.session_state["last_admin_action"] = None
if "draft_query_text" not in st.session_state:
    st.session_state["draft_query_text"] = ""
if "selected_track_ticket_id" not in st.session_state:
    st.session_state["selected_track_ticket_id"] = None

tickets_df = st.session_state["tickets_df"]
reviews_df = st.session_state["reviews_df"]
onboarded_df = st.session_state["onboarded_df"]
inst_priors = artifacts["inst_priors"]
effective_sites = engine.get_effective_site_catalog(artifacts, onboarded_df)
cal_weights = artifacts["cal_weights"]
eval_summary = artifacts["eval_summary"]

# ==============================================================================
# OPTIONAL COLLAPSED SIDEBAR: NORTHERN CAPE PILOT SCOPE & ACADEMIC MONTH
# ==============================================================================
with st.sidebar:
    st.markdown("### Platform Context & Controls")
    scope_options = [
        "Northern Cape Pilot (Active — 6 Sites)",
        f"All Signed-Up Pilot & Scaled Institutions ({len(onboarded_df)} Sites)",
        "National Benchmark View (All 170+ Sites)",
    ]
    scope_mode = st.radio(
        "Institutional Scope",
        scope_options,
        index=0,
    )
    month_options = dict(zip(cal_weights["month"], cal_weights["month_name"] + " — " + cal_weights["academic_stress_window"]))
    selected_month = st.selectbox(
        "Active Academic Month",
        options=list(month_options.keys()),
        index=1,
        format_func=lambda m: month_options[m],
    )
    active_cal_w = float(cal_weights.loc[cal_weights["month"] == selected_month, "calendar_stress_weight"].iloc[0])
    st.metric("Calendar Stress Weight", f"{active_cal_w:.2f}x")
    st.caption("Default scope restricts portals & trackers strictly to Northern Cape Pilot institutions (SPU, NC Urban TVET, NC Rural TVET, UNISA Kimberley).")

if scope_mode.startswith("Northern Cape"):
    scoped_sites = effective_sites[
        (effective_sites["site_id"].isin(engine.NORTHERN_CAPE_PILOT_SITE_IDS))
        | (effective_sites["province"] == "Northern Cape")
        | (effective_sites["institution_name"].str.contains("Northern Cape|Sol Plaatje", case=False, na=False))
    ].copy()
elif scope_mode.startswith("All Signed-Up"):
    scoped_sites = effective_sites[effective_sites["site_id"].isin(onboarded_df["site_id"])].copy()
else:
    scoped_sites = effective_sites.copy()

tickets_scoped = tickets_df[tickets_df["campus_id"].isin(scoped_sites["site_id"])].copy()
if scope_mode.startswith("Northern Cape") and len(tickets_scoped) > 0:
    tickets_scoped = tickets_scoped[tickets_scoped["province"] == "Northern Cape"].copy()

scorecard_all = engine.build_campus_scorecard_table(
    artifacts=artifacts,
    tickets_df=tickets_scoped,
    selected_month=selected_month,
    operational_overrides=st.session_state["ew_overrides"],
    site_catalog=effective_sites,
)
scorecard_scoped = scorecard_all[scorecard_all["site_id"].isin(scoped_sites["site_id"])].copy()

# ==============================================================================
# TOP HEADER BAR (Matches Mockup; Top Sasria Link Removed; Admin Login Icon on Right)
# ==============================================================================
h_left, h_btn, h_pill, h_adm = st.columns([3.1, 1.35, 1.85, 1.0], vertical_alignment="center")
with h_left:
    st.markdown(
        """
        <div style="display:flex; align-items:center; gap:12px;">
            <div style="width:42px; height:42px; border-radius:10px; background:#EFF6FF; border:1px solid #BFDBFE; display:flex; align-items:center; justify-content:center; font-weight:800; color:#1E3A8A; font-size:1.05rem; flex-shrink:0;">
                SV
            </div>
            <div>
                <div style="font-size:1.38rem; font-weight:800; color:#0F172A; line-height:1.15;">Student Voice</div>
                <div style="font-size:0.84rem; color:#475569;">Higher Education Stability &amp; Risk Platform</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with h_btn:
    if st.button("★  Platform Reviews", use_container_width=True, key="nav_reviews"):
        st.session_state["active_page"] = "Learn Hub"
        st.rerun()
with h_pill:
    st.markdown(
        """
        <div style="text-align:right;">
            <span class="sv-pill-live">Public View - No Login Required - Live <span class="sv-dot-green"></span></span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with h_adm:
    adm_user = st.session_state.get("admin_user")
    adm_lbl = f"● Admin ({adm_user['username']})" if adm_user else "Admin Login"
    adm_type = "primary" if st.session_state["active_page"] == "Admin Console" else "secondary"
    if st.button(adm_lbl, type=adm_type, use_container_width=True, key="nav_admin"):
        st.session_state["active_page"] = "Admin Console"
        st.rerun()

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ==============================================================================
# PORTAL SELECTOR STRIP (3 Clean Entry Cards Matching Mockup)
# ==============================================================================
with st.container(border=True):
    st.markdown(
        "<div style='font-size:0.75rem; font-weight:700; letter-spacing:0.05em; color:#64748B; margin-bottom:0.55rem;'>SELECT YOUR PORTAL TO ENTER THE PLATFORM</div>",
        unsafe_allow_html=True,
    )
    pc1, pc2, pc3 = st.columns(3, gap="medium")

    with pc1:
        with st.container(border=True):
            st.markdown("**Enter Student Portal**")
            st.caption("Submit private queries, launch collective petitions, and track SLA resolution stages.")
            st_type = "primary" if st.session_state["active_page"] in ("Overview", "Student Portal") else "secondary"
            if st.button("Access Student Portal →", type=st_type, use_container_width=True, key="btn_portal_student"):
                st.session_state["active_page"] = "Student Portal"
                st.rerun()

    with pc2:
        with st.container(border=True):
            st.markdown("**Enter SRC / Handler Queue**")
            st.caption("Manage campus grievances, triage priority tickets, and coordinate external agency escalations.")
            src_type = "primary" if st.session_state["active_page"] == "SRC Queue" else "secondary"
            if st.button("Access Queue →", type=src_type, use_container_width=True, key="btn_portal_src"):
                st.session_state["active_page"] = "SRC Queue"
                st.rerun()

    with pc3:
        with st.container(border=True):
            st.markdown("**Enter Management Dashboard**")
            st.caption("Access 6-driver campus risk scorecard, early-intervention triggers, and Sasria resilience hub.")
            mgmt_type = "primary" if st.session_state["active_page"] == "Management Dashboard" else "secondary"
            if st.button("Access Dashboard →", type=mgmt_type, use_container_width=True, key="btn_portal_mgmt"):
                st.session_state["active_page"] = "Management Dashboard"
                st.rerun()

# Breadcrumb bar when inside any sub-page
if st.session_state["active_page"] != "Overview":
    b_left, b_right = st.columns([4, 1.3], vertical_alignment="center")
    with b_left:
        st.caption(f"Active Workspace: **Overview  ›  {st.session_state['active_page']}**")
    with b_right:
        if st.button("← Back to National Overview", use_container_width=True, key="btn_back_home"):
            st.session_state["active_page"] = "Overview"
            st.rerun()


# ==============================================================================
# PAGE 1: HOME OVERVIEW (1:1 WITH MOCKUP LAYOUT + 3 VERIFIED LANDING CHARTS)
# ==============================================================================
def render_overview_page():
    st.markdown("### National Higher Education Stability & Risk Overview")
    st.caption("Verified empirical national context (2000–2026) informing our active Northern Cape Pilot (Sol Plaatje University, NC Urban TVET, NC Rural TVET & UNISA Kimberley)")

    sasria_view = engine.get_sasria_hub_view(artifacts)
    ev_hist = sasria_view["event_loss_history"]
    he_total = float(ev_hist.loc[ev_hist["is_student_protest"] == "yes", "claim_amount_zar_not_inflated"].sum())
    non_cat_total = float(ev_hist.loc[ev_hist["year_of_loss"] != 2021, "claim_amount_zar_not_inflated"].sum())
    he_share_pct = (he_total / non_cat_total) * 100.0  # 42.4% verified

    # Load verified infrastructure damage & protest dynamics tables directly from Data/Merged/
    uni_yr = pd.read_csv(engine.MERGED_DIR / "University_Annual_Damage_2005_2014.csv")
    tvet_yr = pd.read_csv(engine.MERGED_DIR / "TVET_Annual_Damage_2000_2014.csv")
    scad = pd.read_csv(engine.MERGED_DIR / "SCAD_Master_Events_OPs.csv")
    fmf_dem = pd.read_csv(engine.MERGED_DIR / "FMF_Student_Grievances_Demands_2015_2016.csv")
    tp_ev = pd.read_csv(engine.MERGED_DIR / "Text_Prov_Incident_Evidence.csv")
    ewn_cput = pd.read_csv(engine.MERGED_DIR / "EWN_CPUT_Incident_Evidence.csv")

    col_chart, col_kpis = st.columns([1.85, 1.0], gap="large")

    with col_chart:
        with st.container(border=True):
            st.markdown("**1. National Higher-Education Infrastructure Damage & Destruction (2000–2026)**")
            st.caption("Direct institutional property damage & repair costs across SA universities and TVETs (Millions ZAR, non-insurance)")

            # Strictly verified infrastructure damage figures across 2000–2026 from Data/Merged/:
            # - 2000–2004: Parliamentary Q1021 TVET annual totals (e.g., 2003 = R7.83k; university Q1021 starts 2005)
            # - 2005–2014: Parliamentary Q1021 combined University + TVET annual totals (peak 2013 = R4.11M)
            # - 2015/16: SAnews quantified 14-university wave (R300.3M)
            # - 2016–2018: Business Day FMF direct university infrastructure damage (R786.0M wave)
            # - 2020–2021: Ministry of Higher Education vandalism repair costs (R32.8M)
            # - 2025: Parliament Higher Education Committee Fort Hare estimate (R250M–R500M; DM ~R300M -> midpoint R375M shown with exact range label)
            # - 2026: Contemporary disputes logged (CPUT, Rhodes) without national quantified Rand total yet (None / marker-free)
            q_base = tvet_yr[["year", "total_damage_cost_zar"]].rename(columns={"total_damage_cost_zar": "tvet_zar"}).merge(
                uni_yr[["year", "total_damage_cost_zar"]].rename(columns={"total_damage_cost_zar": "uni_zar"}),
                on="year",
                how="left",
            )
            q_base["uni_zar"] = q_base["uni_zar"].fillna(0.0)
            q_base["total_m"] = (q_base["tvet_zar"] + q_base["uni_zar"]) / 1e6

            infra_pts = [
                {
                    "Year": int(r["year"]),
                    "ValueM": round(float(r["total_m"]), 4),
                    "Label": f"{int(r['year'])} Q1021 Damage: R{r['total_m']:.2f}M",
                }
                for _, r in q_base.iterrows()
            ] + [
                {"Year": 2015, "ValueM": 300.3, "Label": "2015/16 #FMF Wave (SAnews, 14 Univs): R300.3M"},
                {"Year": 2016, "ValueM": 786.0, "Label": "2015/16–2017/18 Direct University Damage (Business Day): R786.0M"},
                {"Year": 2021, "ValueM": 32.8, "Label": "2020–2021 Ministry Vandalism Repair Costs: R32.8M"},
                {"Year": 2025, "ValueM": 375.0, "Label": "2025 Fort Hare Destruction (Parly R250M–R500M; DM ~R300M)"},
            ]
            chart_pts = pd.DataFrame(infra_pts)

            fig1 = go.Figure()
            fig1.add_trace(
                go.Scatter(
                    x=chart_pts["Year"],
                    y=chart_pts["ValueM"],
                    mode="lines+markers",
                    line=dict(color="#2563EB", width=2.8, shape="spline", smoothing=0.45),
                    marker=dict(size=7, color="#1D4ED8", line=dict(color="white", width=1.4)),
                    fill="tozeroy",
                    fillcolor="rgba(37, 99, 235, 0.11)",
                    text=chart_pts["Label"],
                    hovertemplate="%{text}<extra></extra>",
                )
            )
            annotations = [
                dict(x=2013, y=4.11, text="<b>Pre-FMF Peak (2013): R4.1M</b>", xanchor="center", yanchor="bottom", ax=-24, ay=-28, showarrow=True, arrowhead=0, arrowcolor="#94A3B8", arrowwidth=1, font=dict(size=9.5, color="#475569")),
                dict(x=2015, y=300.3, text="<b>2015/16: R300.3M</b>", xanchor="right", yanchor="middle", ax=-16, ay=-14, showarrow=True, arrowhead=0, arrowcolor="#94A3B8", arrowwidth=1, font=dict(size=10.0, color="#0F172A")),
                dict(x=2016, y=786.0, text="<b>FMF 2015–18: R786.0M</b>", xanchor="center", yanchor="bottom", ax=0, ay=-26, showarrow=True, arrowhead=0, arrowcolor="#94A3B8", arrowwidth=1, font=dict(size=10.2, color="#0F172A")),
                dict(x=2021, y=32.8, text="<b>2020–21 Repairs: R32.8M</b>", xanchor="center", yanchor="bottom", ax=0, ay=-30, showarrow=True, arrowhead=0, arrowcolor="#94A3B8", arrowwidth=1, font=dict(size=10.0, color="#0F172A")),
                dict(x=2025, y=375.0, text="<b>2025 Fort Hare: R250M–R500M</b>", xanchor="right", yanchor="bottom", ax=-12, ay=-28, showarrow=True, arrowhead=0, arrowcolor="#DC2626", arrowwidth=1, font=dict(size=10.0, color="#DC2626")),
            ]
            fig1.update_layout(
                height=315,
                margin=dict(l=12, r=18, t=22, b=10),
                plot_bgcolor="white",
                paper_bgcolor="white",
                xaxis=dict(tickmode="linear", dtick=2, range=[1999.5, 2026.5], gridcolor="#F1F5F9", title=""),
                yaxis=dict(range=[-20, 930], tickprefix="R", ticksuffix="M", gridcolor="#F1F5F9", title=""),
                annotations=annotations,
                showlegend=False,
            )
            st.plotly_chart(fig1, use_container_width=True)
            st.caption("Sources: Parliamentary Q1021 (2000–2014), SAnews (2016), Business Day (2018), Ministry Repair Report (2021), Parliament/DM (2025); 2026 national Rand total pending quantification.")

    with col_kpis:
        st.markdown(
            f"""
            <div class="sv-kpi-card">
                <div class="sv-kpi-val">{he_share_pct:.1f}%</div>
                <div class="sv-kpi-title">Higher-Education Special Share</div>
                <div class="sv-kpi-desc">Three university protest waves (R779.6M across 2015, 2016 &amp; 2025) account for {he_share_pct:.1f}% of South Africa's non-catastrophic major Sasria losses (1994–2025).</div>
            </div>
            <div class="sv-kpi-card">
                <div class="sv-kpi-val">57.1%</div>
                <div class="sv-kpi-title">External Bottleneck &amp; Fee Share</div>
                <div class="sv-kpi-desc">57.1% of coded incidents stem from Funding/NSFAS delays (28.6%) &amp; Fee/Debt disputes (28.6%). In 2026, over R9.5bn in unpaid NSFAS tuition fees and a &gt;R20bn shortfall force delayed final institutional payments—requiring explicit external-agency tracking.</div>
            </div>
            <div class="sv-kpi-card">
                <div class="sv-kpi-val">{eval_summary['model_2_early_warning']['scorecard_roc_auc']:.3f} ROC-AUC</div>
                <div class="sv-kpi-title">Early-Warning Model Accuracy</div>
                <div class="sv-kpi-desc">Out-of-time validated discrimination using the 6-Driver Risk Scorecard (2023–2026); High tier captures 48.5% risk in 16.7% of months.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Row 2: Two Student Protest Dynamics Charts (Completing 3 Landing Page Charts!)
    dyn_left, dyn_right = st.columns(2, gap="large")

    with dyn_left:
        with st.container(border=True):
            st.markdown("**2. Protest Dynamics: Academic-Calendar Timing (SCAD, 2000–2017)**")
            st.caption("Monthly share of education protest events (%) vs. general national conflict—showing registration & pre-exam spikes")

            month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            scad_m = scad[scad["stmo"].between(1, 12)]
            mo_all = (scad_m.groupby("stmo")["eventid"].count().reindex(range(1, 13), fill_value=0))
            mo_edu = (scad_m[scad_m["education_candidate_flag"]].groupby("stmo")["eventid"].count().reindex(range(1, 13), fill_value=0))
            seas_df = pd.DataFrame({
                "Month": month_names,
                "Education Protests (%)": (mo_edu / mo_edu.sum() * 100).round(1).values,
                "All SA Unrest (%)": (mo_all / mo_all.sum() * 100).round(1).values,
            })

            fig2 = go.Figure()
            fig2.add_vrect(
                x0=0.5, x1=2.5, fillcolor="rgba(37, 99, 235, 0.08)", line_width=0,
                annotation_text="Registration (38.5%)", annotation_position="top",
                annotation_font=dict(size=10.5, color="#1E40AF"),
            )
            fig2.add_vrect(
                x0=7.5, x1=9.5, fillcolor="rgba(217, 119, 6, 0.09)", line_width=0,
                annotation_text="Pre-Exam / Fees (46.2%)", annotation_position="top",
                annotation_font=dict(size=10.5, color="#92400E"),
            )
            fig2.add_trace(go.Bar(x=seas_df["Month"], y=seas_df["All SA Unrest (%)"], name="All SA Unrest (%)", marker_color="#CBD5E1"))
            fig2.add_trace(go.Bar(x=seas_df["Month"], y=seas_df["Education Protests (%)"], name="Education Protests (%, n=13)", marker_color="#2563EB"))
            fig2.update_layout(
                barmode="group",
                height=290,
                margin=dict(l=10, r=10, t=38, b=10),
                plot_bgcolor="white",
                paper_bgcolor="white",
                yaxis=dict(range=[0, 42], ticksuffix="%", gridcolor="#F1F5F9", title=""),
                legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="right", x=1.0),
            )
            st.plotly_chart(fig2, use_container_width=True)

    with dyn_right:
        with st.container(border=True):
            st.markdown("**3. Protest Dynamics: Root Grievance Drivers & Escalation Rates**")
            st.caption("Coded South African higher-education grievances (2015–2026, n=21) & SCAD escalation rate comparison")

            def _norm_griev(val):
                s = str(val).lower()
                if "nsfas" in s or "funding" in s:
                    return "Funding / NSFAS Delays"
                if "fee" in s or "debt" in s or "financial recovery" in s:
                    return "Fees / Debt / Recovery"
                if "transformation" in s or "curriculum" in s or "language" in s:
                    return "Transformation / Curriculum"
                if "governance" in s or "communication" in s or "engagement" in s:
                    return "Governance / Communication"
                if "accommodation" in s:
                    return "Accommodation"
                if "outsourcing" in s or "labour" in s:
                    return "Outsourcing / Labour"
                return "Safety / GBV"

            themes = (
                list(fmf_dem["grievance_category_assigned"].map(_norm_griev))
                + list(tp_ev["grievance_category"].map(_norm_griev))
                + list(ewn_cput["Grievance_Category"].map(_norm_griev))
            )
            t_counts = pd.Series(themes).value_counts().sort_values(ascending=True)
            t_df = pd.DataFrame({"Driver": t_counts.index, "Count": t_counts.values, "Pct": (t_counts.values / len(themes) * 100).round(1)})

            fig3 = go.Figure(
                go.Bar(
                    x=t_df["Count"],
                    y=t_df["Driver"],
                    orientation="h",
                    marker_color=["#2563EB" if "Funding" in d or "Fees" in d else "#64748B" for d in t_df["Driver"]],
                    text=[f"{c} ({p:.1f}%)" for c, p in zip(t_df["Count"], t_df["Pct"])],
                    textposition="outside",
                )
            )
            fig3.update_layout(
                height=290,
                margin=dict(l=10, r=42, t=20, b=10),
                plot_bgcolor="white",
                paper_bgcolor="white",
                xaxis=dict(range=[0, 8.2], gridcolor="#F1F5F9", title="Coded Demands / Incidents (n=21)"),
                yaxis=dict(title=""),
                showlegend=False,
            )
            st.plotly_chart(fig3, use_container_width=True)

    # Bottom Core Sasria Resilience Context Card (With BLUE button cleanly inside the card border!)
    with st.container(border=True):
        st.markdown("#### Sasria Resilience Context — Special-Risk Exposure & Coverage Framework")
        s1, s2, s3, s4 = st.columns([1.15, 1.15, 1.15, 1.35], vertical_alignment="center")
        with s1:
            st.markdown("**Riot & Public Disorder**")
            st.caption("Physical loss or damage from civil unrest, community protests, and campus disturbances.")
        with s2:
            st.markdown("**Strikes & Labour Disturbances**")
            st.caption("Asset damage arising from industrial actions, work stoppages, and institutional disputes.")
        with s3:
            st.markdown("**Civil Commotion & Looting**")
            st.caption("Protection for infrastructure loss, vandalism, and facility damage during public disruptions.")
        with s4:
            st.markdown(
                """
                <div style="display:flex; justify-content:flex-end; width:100%;">
                    <a class="sv-blue-btn" href="https://sasria.co.za/?p=169" target="_blank">
                        Visit Official Sasria Site: www.sasria.co.za ↗
                    </a>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Disclosure Banner
    st.markdown(
        """
        <div class="sv-disclosure">
            <strong>DISCLOSURE:</strong> This is an early-intervention and educational framework using de-identified data; it is <strong>NOT</strong> a student surveillance tool.
            Protesting is a constitutional and fundamental student right; however, institutional infrastructure damage represents a direct, shared academic cost.
            Every instance of property destruction diverts crucial funding from bursaries, accommodation, and essential learning facilities, compounding academic disruption.
        </div>
        <div class="sv-footer">
            Student Voice · Higher Education Stability &amp; Risk Platform · 2026 Deployment · Compliance with POPIA · Sasria Special Risk Insurance Reference Standards
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# PAGE 2: STUDENT PORTAL
# ==============================================================================
def render_student_portal():
    if scope_mode.startswith("Northern Cape"):
        st.markdown(
            "<span class='sv-pilot-badge'>Northern Cape Pilot Active · Showing ONLY Northern Cape Institutions (SPU, NC Urban TVET, NC Rural TVET, UNISA Kimberley)</span>",
            unsafe_allow_html=True,
        )

    # Interactive Persistent Confirmation Receipt (bridges Norman's Gulf of Evaluation & reduces Memory load)
    receipt = st.session_state.get("last_submitted_receipt")
    if receipt:
        with st.container():
            st.markdown(
                f"""
                <div class="sv-receipt">
                    <div style="font-size:1.05rem; font-weight:800; margin-bottom:0.25rem;">
                        Submission Confirmed — Ticket {receipt['ticket_id']} Logged Successfully
                    </div>
                    <div style="font-size:0.88rem; line-height:1.45;">
                        <strong>Campus:</strong> {receipt['institution_name']} — {receipt['campus_name']} ({receipt['province']})<br>
                        <strong>Expected Response Duration (SLA):</strong> {receipt['response_duration_text']}<br>
                        <strong>Assigned SRC Contact:</strong> {receipt['assigned_src_officer']}<br>
                        <strong>Assigned School Management:</strong> {receipt['assigned_deputy']} ({receipt['assigned_department']}) · Escalation Sponsor: {receipt['assigned_management_executive']}<br>
                        <strong>External Agency Flag:</strong> {receipt['external_agency_tag']} · <strong>Escalation Stage:</strong> {receipt['escalation_stage_label']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            r_c1, r_c2, r_c3, r_c4 = st.columns(4)
            r_c1.metric("Ticket Number", receipt["ticket_id"])
            r_c2.metric("Response SLA Window", f"{receipt['sla_days']} working days")
            r_c3.metric("Target Deadline", receipt["expected_response_by"])
            r_c4.metric("Priority Tier", f"{receipt['priority_label']} ({receipt['priority_score']}/100)")
            st.progress(0.25, text="Resolution Progress: Step 1 of 4 — Ticket Logged, Routed to SRC & School Management")

            rc_b1, rc_b2 = st.columns([1.4, 1.0])
            with rc_b1:
                receipt_txt = (
                    f"STUDENT VOICE — SUBMISSION RECEIPT\n"
                    f"Ticket Number: {receipt['ticket_id']}\n"
                    f"Date Reported: {receipt['date_reported']}\n"
                    f"Institution: {receipt['institution_name']} — {receipt['campus_name']} ({receipt['province']})\n"
                    f"Category: {receipt['predicted_category']} (Stage {receipt['escalation_stage_num']})\n"
                    f"Response SLA: {receipt['response_duration_text']}\n"
                    f"Assigned SRC Officer: {receipt['assigned_src_officer']}\n"
                    f"Assigned School Management: {receipt['assigned_deputy']} ({receipt['assigned_department']})\n"
                    f"Executive Escalation Sponsor: {receipt['assigned_management_executive']}\n"
                    f"External Agency Tag: {receipt['external_agency_tag']}\n"
                )
                st.download_button(
                    "Download Official Confirmation Receipt (.txt)",
                    data=receipt_txt,
                    file_name=f"{receipt['ticket_id']}_receipt.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            with rc_b2:
                if st.button("Dismiss Confirmation Banner", use_container_width=True, key="dismiss_receipt_btn"):
                    st.session_state["last_submitted_receipt"] = None
                    st.rerun()

    if st.session_state.get("last_student_action"):
        st.success(st.session_state["last_student_action"])
        if st.button("Clear Notice", key="clear_student_action"):
            st.session_state["last_student_action"] = None
            st.rerun()

    st.markdown("### Student Portal — Submit Query, Petition & Track Resolution")
    st.caption("Guided 3-step intake: every submission receives an automated tracking ID, SLA response deadline, and named SRC + School Management accountability.")

    col_form, col_preview = st.columns([1.25, 1.0], gap="large")
    with col_form:
        with st.container(border=True):
            st.markdown("**Step 1 · Select Northern Cape Campus & Submission Type**")
            site_labels = {
                r["site_id"]: f"{r['institution_name']} — {r['campus_or_site_name']} ({r['sector']}, {r['province']})"
                for _, r in scoped_sites.iterrows()
            }
            chosen_site_id = st.selectbox("Select Campus / TVET College", options=list(site_labels.keys()), format_func=lambda k: site_labels[k])
            sub_type = st.radio("Submission Type", ["Private Query", "Collective Petition"], horizontal=True)

            st.markdown("**Step 2 · Describe Issue (or tap a quick example to preview triage)**")
            ex1, ex2, ex3 = st.columns(3)
            if ex1.button("NSFAS Allowance Delay", use_container_width=True, key="ex_nsfas"):
                st.session_state["draft_query_text"] = "NSFAS meal and book allowances for February have not been paid yet, affecting first-year registration."
            if ex2.button("Res Geyser / Water Fault", use_container_width=True, key="ex_res"):
                st.session_state["draft_query_text"] = "Broken hot-water geyser and leaking pipe in residence Block A affecting 40 students for 3 days."
            if ex3.button("Fee Debt Clearance Block", use_container_width=True, key="ex_debt"):
                st.session_state["draft_query_text"] = "Historic fee arrears are blocking registration and financial clearance even after payment arrangement."

            q_text = st.text_area(
                "Describe your query or grievance clearly",
                key="draft_query_text",
                placeholder="Example: NSFAS meal and book allowances for February have not been paid yet, affecting registration...",
                height=110,
            )

            st.markdown("**Step 3 · Scope, Repeat History & Submit**")
            c1, c2, c3 = st.columns(3)
            with c1:
                stu_affected = st.number_input("Students Affected", min_value=1, max_value=5000, value=25 if sub_type == "Collective Petition" else 1)
            with c2:
                prev_reps = st.number_input("Prior Unanswered Attempts", min_value=0, max_value=20, value=1 if sub_type == "Collective Petition" else 0)
            with c3:
                pet_sigs = st.number_input("Petition Signatures", min_value=1, max_value=5000, value=30 if sub_type == "Collective Petition" else 1, disabled=(sub_type == "Private Query"))

            submitted = st.button("Submit to Student-Voice Ledger", type="primary", use_container_width=True)

    sample_txt = q_text.strip() if q_text.strip() else "NSFAS allowance disbursement delayed for registration."
    preview = engine.classify_query(
        text=sample_txt,
        artifacts=artifacts,
        is_collective=(sub_type == "Collective Petition"),
        students_affected=int(stu_affected),
        previous_reports=int(prev_reps),
        days_open=0,
        month=selected_month,
        petition_signatures=int(pet_sigs),
    )

    with col_preview:
        with st.container(border=True):
            st.markdown("#### Live Automated Triage Preview (Hybrid NLP + Rules)")
            st.caption("Instant experiential preview so you see who handles your ticket and when to expect a reply *before* submitting.")
            p_col1, p_col2 = st.columns(2)
            p_col1.metric("Suggested Category", preview["predicted_category"])
            p_col2.metric("Model Confidence", f"{preview['tfidf_confidence']*100:.1f}%")
            st.progress(min(max(float(preview["tfidf_confidence"]), 0.0), 1.0), text="Classifier Confidence Gauge (Flags <65% for Handler Review)")
            p_col3, p_col4 = st.columns(2)
            p_col3.metric("External Agency Tag", preview["external_agency_tag"])
            p_col4.metric("Priority Score", f"{preview['priority_score']}/100 ({preview['priority_label']})")
            st.info(
                f"**Assigned SRC Contact:** {preview['assigned_src_officer']}  \n"
                f"**Assigned School Management:** {preview['assigned_deputy']} ({preview['assigned_department']})  \n"
                f"**Escalation Sponsor:** {preview['assigned_management_executive']}  \n"
                f"**Response Duration (SLA):** {preview['response_duration_text']}  \n"
                f"**Escalation Ladder:** {preview['escalation_stage_label']}"
            )
            if preview["needs_human_review"]:
                st.warning("Confidence < 65%: Automatically flagged for SRC/Handler confirmation (Domain-Lexicon Fallback applied).")

    if submitted:
        if not q_text.strip():
            st.error("Please enter a grievance description (or tap one of the quick examples above) before submitting.")
        else:
            site_row = effective_sites[effective_sites["site_id"] == chosen_site_id].iloc[0]
            existing_nums = [
                int(str(tid).split("-")[-1])
                for tid in tickets_df["ticket_id"].tolist()
                if str(tid).split("-")[-1].isdigit()
            ]
            next_num = (max(existing_nums) + 1) if existing_nums else (len(tickets_df) + 101)
            new_id = f"SV-2026-{next_num:04d}"
            new_rec = {
                "ticket_id": new_id,
                "campus_id": chosen_site_id,
                "institution_name": site_row["institution_name"],
                "campus_name": site_row["campus_or_site_name"],
                "province": site_row["province"],
                "sector": site_row["sector"],
                "submission_type": sub_type,
                "petition_signatures": int(pet_sigs),
                "students_affected": int(stu_affected),
                "previous_reports": int(prev_reps),
                "days_open": 0,
                "date_reported": datetime.now().strftime("%Y-%m-%d"),
                "status": "Submitted (Awaiting Handler)",
                "handler_confirmed": False,
                "contested_by_student": False,
                "query_text": q_text.strip(),
                "illustrative_demo": False,
                "last_updated": datetime.now().strftime("%Y-%m-%d"),
                **preview,
            }
            updated = pd.concat([pd.DataFrame([new_rec]), tickets_df], ignore_index=True)
            st.session_state["tickets_df"] = updated
            st.session_state["last_submitted_receipt"] = new_rec
            st.session_state["selected_track_ticket_id"] = new_id
            engine.save_tickets(updated)
            st.toast(f"Ticket {new_id} submitted — SLA: {preview['sla_days']} days ({preview['assigned_src_officer']})")
            st.rerun()

    with st.container(border=True):
        scope_caption = "Northern Cape Pilot Institutions Only (Sol Plaatje University, NC Urban TVET, NC Rural TVET, UNISA Kimberley)" if scope_mode.startswith("Northern Cape") else "All Scoped Institutions"
        st.markdown("#### Live Grievance & Petition Status Tracker")
        st.caption(f"Showing **{len(tickets_scoped)}** tracked cases · **{scope_caption}**")

        f1, f2 = st.columns([1.4, 1.0])
        with f1:
            inst_opts = ["All Northern Cape Pilot Institutions"] + sorted(tickets_scoped["institution_name"].unique().tolist())
            inst_filter = st.selectbox("Filter by Institution", options=inst_opts, key="tracker_inst_filter")
        with f2:
            status_filter = st.selectbox("Filter by Status", options=["All", "Open Only", "Overdue (>=7 Days)", "Resolved"], key="tracker_status_filter")

        view_df = tickets_scoped.copy()
        if inst_filter != "All Northern Cape Pilot Institutions":
            view_df = view_df[view_df["institution_name"] == inst_filter]
        if status_filter == "Open Only":
            view_df = view_df[view_df["status"] != "Resolved"]
        elif status_filter == "Overdue (>=7 Days)":
            view_df = view_df[(view_df["days_open"] >= 7) & (view_df["status"] != "Resolved")]
        elif status_filter == "Resolved":
            view_df = view_df[view_df["status"] == "Resolved"]

        disp_cols = [
            "ticket_id", "institution_name", "campus_name", "province", "submission_type",
            "predicted_category", "assigned_src_officer", "assigned_deputy",
            "sla_days", "days_open", "status", "contested_by_student",
        ]
        st.dataframe(view_df[disp_cols], use_container_width=True, hide_index=True)

        if len(view_df) > 0:
            t_options = view_df["ticket_id"].tolist()
            default_idx = t_options.index(st.session_state["selected_track_ticket_id"]) if st.session_state.get("selected_track_ticket_id") in t_options else 0
            st.markdown("##### Interactive Ticket Ownership, SLA & Feedback Inspector")
            sel_tid = st.selectbox(
                "Select a Ticket to inspect timeline, assigned SRC/Management contacts, or submit feedback:",
                options=t_options,
                index=default_idx,
                format_func=lambda tid: f"{tid} — {view_df.loc[view_df['ticket_id']==tid, 'institution_name'].iloc[0]} ({view_df.loc[view_df['ticket_id']==tid, 'predicted_category'].iloc[0]})",
                key="tracker_inspect_tid",
            )
            st.session_state["selected_track_ticket_id"] = sel_tid
            t_row = tickets_df[tickets_df["ticket_id"] == sel_tid].iloc[0]

            # Visual 4-step external cognition status bar
            st_str = str(t_row["status"]).lower()
            step_pct = 1.0 if "resolved" in st_str else (0.75 if ("progress" in st_str or "escalat" in st_str or "overdue" in st_str) else (0.50 if ("assigned" in st_str or "review" in st_str or "awaiting" in st_str) else 0.25))
            st.progress(step_pct, text=f"Resolution Stage: {t_row['status']} · Escalation Ladder: {t_row['escalation_stage_label']}")

            ic1, ic2, ic3 = st.columns(3)
            ic1.info(
                f"**Ticket:** `{t_row['ticket_id']}`  \n"
                f"**Campus:** {t_row['institution_name']} ({t_row['campus_name']})  \n"
                f"**Response Duration (SLA):** {t_row['sla_days']} days (Open: {t_row['days_open']}d · Target: {t_row.get('expected_response_by', 'Tracked')})"
            )
            ic2.info(
                f"**Assigned SRC Officer:**  \n{t_row.get('assigned_src_officer', 'SRC Campus Liaison Officer')}  \n"
                f"**Students Affected / Signatures:** {int(t_row['students_affected'])} / {int(t_row['petition_signatures'])}"
            )
            ic3.info(
                f"**Assigned School Management:**  \n{t_row['assigned_deputy']}  \n"
                f"**Office:** {t_row['assigned_department']}  \n"
                f"**External Body:** {t_row['external_agency_tag']}"
            )

            act1, act2, act3 = st.columns(3)
            with act1:
                if st.button("+1 Co-Sign / Support Issue", use_container_width=True, key="btn_cosign"):
                    idx = tickets_df["ticket_id"] == sel_tid
                    tickets_df.loc[idx, "students_affected"] = int(t_row["students_affected"]) + 1
                    if t_row["submission_type"] == "Collective Petition" or int(t_row["students_affected"]) + 1 >= 10:
                        tickets_df.loc[idx, "petition_signatures"] = int(t_row["petition_signatures"]) + 1
                    st.session_state["tickets_df"] = tickets_df
                    st.session_state["last_student_action"] = f"Added your support (+1) to {sel_tid} ({t_row['institution_name']}). Updated students affected: {int(t_row['students_affected']) + 1}."
                    engine.save_tickets(tickets_df)
                    st.toast(f"Support recorded on {sel_tid}")
                    st.rerun()
            with act2:
                if st.button("Flag Category for Human Review", use_container_width=True, key="btn_flag_review"):
                    idx = tickets_df["ticket_id"] == sel_tid
                    tickets_df.loc[idx, "contested_by_student"] = True
                    tickets_df.loc[idx, "needs_human_review"] = True
                    st.session_state["tickets_df"] = tickets_df
                    st.session_state["last_student_action"] = f"Ticket {sel_tid} flagged for manual SRC & Handler category check."
                    engine.save_tickets(tickets_df)
                    st.toast(f"{sel_tid} flagged for review")
                    st.rerun()
            with act3:
                if st.button("Confirm Issue Resolved", use_container_width=True, key="btn_mark_resolved"):
                    idx = tickets_df["ticket_id"] == sel_tid
                    tickets_df.loc[idx, "status"] = "Resolved"
                    tickets_df.loc[idx, "last_updated"] = datetime.now().strftime("%Y-%m-%d")
                    st.session_state["tickets_df"] = tickets_df
                    st.session_state["last_student_action"] = f"Marked {sel_tid} as Resolved. Thank you for closing the feedback loop!"
                    engine.save_tickets(tickets_df)
                    st.toast(f"{sel_tid} marked Resolved")
                    st.rerun()


# ==============================================================================
# PAGE 3: SRC & HANDLER QUEUE
# ==============================================================================
def render_src_queue():
    if scope_mode.startswith("Northern Cape"):
        st.markdown(
            "<span class='sv-pilot-badge'>Northern Cape Pilot Active · SRC & Handler Queue Scoped Strictly to Northern Cape Institutions</span>",
            unsafe_allow_html=True,
        )
    if st.session_state.get("last_src_action"):
        st.success(st.session_state["last_src_action"])
        if st.button("Clear SRC Confirmation", key="clear_src_action"):
            st.session_state["last_src_action"] = None
            st.rerun()

    st.markdown("### SRC & Handler Queue — SLA Triage & Retraining Feedback")
    st.caption("Never shared with campus security, brokers, or insurers. Handlers confirm classifications and log corrections for scheduled pilot retraining.")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Open Tickets", int((tickets_scoped["status"] != "Resolved").sum()))
    k2.metric("Overdue (>=7 Days Open)", int(((tickets_scoped["days_open"] >= 7) & (tickets_scoped["status"] != "Resolved")).sum()))
    k3.metric("External Agency Bottlenecks", int((tickets_scoped["external_agency_tag"] != "None").sum()))
    k4.metric("Needs Handler Review", int(tickets_scoped["needs_human_review"].sum()))

    with st.container(border=True):
        ext_filter = st.multiselect(
            "Filter by External Agency Dependency",
            options=sorted(tickets_scoped["external_agency_tag"].unique().tolist()),
            default=sorted(tickets_scoped["external_agency_tag"].unique().tolist()),
        )
        queue_df = tickets_scoped[tickets_scoped["external_agency_tag"].isin(ext_filter)].sort_values(
            ["priority_score", "days_open"], ascending=[False, False]
        )
        st.dataframe(
            queue_df[[
                "ticket_id", "institution_name", "campus_name", "predicted_category", "tfidf_confidence",
                "needs_human_review", "external_agency_tag", "priority_score", "days_open", "sla_days",
                "assigned_src_officer", "assigned_deputy", "status", "handler_confirmed",
            ]],
            use_container_width=True,
            hide_index=True,
        )

    with st.container(border=True):
        st.markdown("#### Handler Confirmation & Retraining Feedback (`Monitoring/handler_corrections_log.csv`)")
        if len(tickets_scoped) == 0:
            st.info("No tickets currently fall under this institutional filter.")
        else:
            col_h1, col_h2, col_h3 = st.columns(3)
            with col_h1:
                edit_id = st.selectbox("Select Ticket to Review / Update", options=tickets_scoped["ticket_id"].tolist(), key="src_edit_id")
                cur_row = tickets_df[tickets_df["ticket_id"] == edit_id].iloc[0]
            with col_h2:
                cats = artifacts["lex_rules"]["categories"]
                new_cat = st.selectbox("Confirm / Correct Category", options=cats, index=cats.index(cur_row["predicted_category"]) if cur_row["predicted_category"] in cats else 0)
            with col_h3:
                statuses = ["Submitted (Awaiting Handler)", "Assigned to Handler", "In Review", "In Progress (External NSFAS)", "Awaiting Academic Registry", "Overdue / Escalated", "Resolved"]
                cur_st_idx = statuses.index(cur_row["status"]) if cur_row["status"] in statuses else 0
                new_status = st.selectbox("Update Ticket Status", options=statuses, index=cur_st_idx)

            note_txt = st.text_input("Handler Action Note (de-identified)", placeholder="e.g., Escalated NSFAS allowance batch list to regional office; SRC briefed.")
            if st.button("Confirm Review & Log to Monitoring", type="primary"):
                idx_mask = tickets_df["ticket_id"] == edit_id
                monitoring_utils.log_handler_correction(
                    repo_root=REPO_ROOT,
                    ticket_id=edit_id,
                    campus_id=str(cur_row["campus_id"]),
                    predicted_category=str(cur_row["predicted_category"]),
                    corrected_category=new_cat,
                    predicted_confidence=float(cur_row["tfidf_confidence"]),
                    handler_role="Student Affairs / SRC Liaison",
                    notes=note_txt,
                )
                dept, deputy, src_off, mgmt_exec, _, sla_d = engine.DEPARTMENT_ROUTING.get(
                    new_cat, engine.DEPARTMENT_ROUTING["Communication"]
                )
                tickets_df.loc[idx_mask, "predicted_category"] = new_cat
                tickets_df.loc[idx_mask, "assigned_department"] = dept
                tickets_df.loc[idx_mask, "assigned_deputy"] = deputy
                tickets_df.loc[idx_mask, "assigned_src_officer"] = src_off
                tickets_df.loc[idx_mask, "assigned_management_executive"] = mgmt_exec
                tickets_df.loc[idx_mask, "sla_days"] = sla_d
                tickets_df.loc[idx_mask, "status"] = new_status
                tickets_df.loc[idx_mask, "handler_confirmed"] = True
                tickets_df.loc[idx_mask, "needs_human_review"] = False
                tickets_df.loc[idx_mask, "last_updated"] = datetime.now().strftime("%Y-%m-%d")
                st.session_state["tickets_df"] = tickets_df
                st.session_state["last_src_action"] = (
                    f"Confirmed {edit_id} ({cur_row['institution_name']}) · Category: {new_cat} · Status: {new_status} · "
                    f"Assigned SRC: {src_off} · Management: {deputy} ({sla_d}d SLA). Logged to Monitoring audit."
                )
                engine.save_tickets(tickets_df)
                monitoring_utils.snapshot_drift_audit(REPO_ROOT, tickets_scoped, scorecard_all)
                st.toast(f"Updated {edit_id} ({new_status})")
                st.rerun()

        corr_log = monitoring_utils.load_handler_corrections(REPO_ROOT)
        if len(corr_log) > 0:
            with st.expander(f"View Logged Handler Corrections ({len(corr_log)} entries)"):
                st.dataframe(corr_log.tail(10), use_container_width=True, hide_index=True)


# ==============================================================================
# PAGE 4: MANAGEMENT DASHBOARD (6-DRIVER SCORECARD + CORE SASRIA HUB)
# ==============================================================================
def render_management_dashboard():
    if scope_mode.startswith("Northern Cape"):
        st.markdown(
            "<span class='sv-pilot-badge'>Northern Cape Pilot Active · Showing 6 Northern Cape Campuses &amp; TVET Colleges</span>",
            unsafe_allow_html=True,
        )
    if st.session_state.get("last_mgmt_action"):
        st.success(st.session_state["last_mgmt_action"])
        if st.button("Clear Notice", key="clear_mgmt_action"):
            st.session_state["last_mgmt_action"] = None
            st.rerun()

    st.markdown("### Management Dashboard — Early-Warning Scorecard & Sasria Resilience")
    sub_tab_ew, sub_tab_sasria = st.tabs(["Campus Early-Warning Scorecard (6 Drivers)", "Core Sasria Resilience Hub (Isolated)"])

    with sub_tab_ew:
        mc1, mc2, mc3, mc4 = st.columns(4)
        mc1.metric("High Escalation Pressure (>=65)", int((scorecard_scoped["risk_tier"] == "High").sum()))
        mc2.metric("Medium Pressure (35–64)", int((scorecard_scoped["risk_tier"] == "Medium").sum()))
        mc3.metric("Low Pressure (<35)", int((scorecard_scoped["risk_tier"] == "Low").sum()))
        mc4.metric("Zero/Unreported Caution Sites", int(scorecard_scoped["is_unreported_or_zero_caution"].sum()))

        with st.container(border=True):
            show_sc = scorecard_scoped[[
                "site_id", "institution_name", "campus_or_site_name", "sector", "province",
                "score_0_100", "risk_tier", "open_tickets", "overdue_tickets", "nsfas_tickets",
                "is_unreported_or_zero_caution",
            ]].head(20)
            st.dataframe(show_sc, use_container_width=True, hide_index=True)

        col_sim, col_drv = st.columns([1.0, 1.2], gap="large")
        with col_sim:
            with st.container(border=True):
                st.markdown("#### Campus Driver Inspector & Stress Simulator")
                inspect_opts = {
                    r["site_id"]: f"{r['institution_name']} — {r['campus_or_site_name']} ({r['risk_tier']}: {r['score_0_100']})"
                    for _, r in scorecard_scoped.iterrows()
                }
                sel_sid = st.selectbox("Inspect / Simulate Campus", options=list(inspect_opts.keys()), format_func=lambda k: inspect_opts[k])
                sel_row = scorecard_scoped[scorecard_scoped["site_id"] == sel_sid].iloc[0]
                st.markdown(
                    f"**Current Tier:** <span class='tier-badge tier-{sel_row['risk_tier']}'>{sel_row['risk_tier']} ({sel_row['score_0_100']}/100)</span>",
                    unsafe_allow_html=True,
                )
                if sel_row["is_unreported_or_zero_caution"]:
                    st.info("Caution Flag active: Historical Q1021 damage was R0 or unreported. Risk is driven by live stress & backlog.")

                sim_delay = st.slider("NSFAS / Funding Delay Rate (per student)", 0.0, 0.20, 0.08 if sel_row["nsfas_tickets"] > 0 else 0.03, 0.01)
                sim_excl = st.slider("Financial Exclusion Rate (per student)", 0.0, 0.10, 0.03 if sel_row["overdue_tickets"] > 0 else 0.01, 0.005)
                sim_griev = st.slider("Live Unresolved Grievances (per 1k students)", 0.0, 20.0, float(min(sel_row["open_tickets"] * 4.0, 20.0)), 0.5)
                sim_prior = st.slider("Prior 3-Month Protest Momentum", 0, 5, 1 if sel_row["overdue_tickets"] > 0 else 0)

                sb1, sb2 = st.columns([1.4, 1.0])
                with sb1:
                    if st.button("Apply Live Simulation to Campus Scorecard", type="primary", use_container_width=True):
                        st.session_state["ew_overrides"][sel_sid] = {
                            "funding_delay_rate": sim_delay,
                            "financial_exclusion_rate": sim_excl,
                            "service_complaint_rate": 0.015,
                            "grievances_per_1k_students": sim_griev,
                            "prior_protests_3m": sim_prior,
                        }
                        st.session_state["last_mgmt_action"] = f"Applied live stress simulation to {sel_row['institution_name']} ({sel_row['campus_or_site_name']})."
                        st.toast("Simulation updated")
                        st.rerun()
                with sb2:
                    if st.button("Reset Simulation", use_container_width=True):
                        st.session_state["ew_overrides"] = {}
                        st.session_state["last_mgmt_action"] = "Reset campus scorecard overrides to live Northern Cape ledger baseline."
                        st.toast("Simulation reset")
                        st.rerun()

        with col_drv:
            with st.container(border=True):
                st.markdown("#### Driver Contributions (0–100 Index Breakdown)")
                drv_map = {
                    "funding_delay_rate": "NSFAS / Funding Delay Rate (25%)",
                    "financial_exclusion_rate": "Financial Exclusion Rate (20%)",
                    "service_complaint_rate": "Service Complaint Rate (15%)",
                    "grievances_per_1k_students": "Live Ticket Pressure / 1k (15%)",
                    "prior_protests_3m": "Prior 3-Month Momentum (15%)",
                    "target_calendar_stress_weight": "Academic Calendar Window (10%)",
                }
                drv_df = pd.DataFrame([
                    {"Driver": drv_map[k], "Points": v} for k, v in sel_row["driver_contributions"].items()
                ]).sort_values("Points", ascending=True)

                fig_drv = px.bar(
                    drv_df, x="Points", y="Driver", orientation="h",
                    color="Points", color_continuous_scale=["#0D9488", "#D97706", "#DC2626"],
                    title=f"Scorecard Breakdown — {sel_row['institution_name']} ({sel_row['score_0_100']}/100)",
                )
                fig_drv.update_layout(height=330, margin=dict(l=10, r=20, t=42, b=20), coloraxis_showscale=False)
                st.plotly_chart(fig_drv, use_container_width=True)

                if sel_row["risk_tier"] == "High":
                    st.error("Action: Convene Student Affairs + SRC + Financial Aid desk within 48h; publish NSFAS batch update.")
                elif sel_row["risk_tier"] == "Medium":
                    st.warning("Action: Clear overdue (>7d) tickets before registration/exam deadlines.")
                else:
                    st.success("Action: Maintain standard SLA tracking and Learn Hub outreach.")

    with sub_tab_sasria:
        st.markdown(
            """
            <div class="sv-firewall">
                <strong>Privacy &amp; POPIA Firewall Enforced:</strong> This core institutional pillar operates on an isolated loader.
                <strong>Zero student queries, names, or ticket-level grievance records</strong> ever reach Sasria, brokers, or insurers.
            </div>
            """,
            unsafe_allow_html=True,
        )
        sasria_view = engine.get_sasria_hub_view(artifacts)
        ev_hist = sasria_view["event_loss_history"]
        non_cat = ev_hist[ev_hist["year_of_loss"] != 2021].sort_values("claim_amount_zar_not_inflated", ascending=True).tail(10)
        he_total = float(ev_hist.loc[ev_hist["is_student_protest"] == "yes", "claim_amount_zar_not_inflated"].sum())
        non_cat_total = float(ev_hist.loc[ev_hist["year_of_loss"] != 2021, "claim_amount_zar_not_inflated"].sum())

        sc1, sc2, sc3 = st.columns(3)
        sc1.metric("HEI Student Protest Claims (3 Major Waves)", f"R{he_total/1e6:,.1f}m")
        sc2.metric("Share of Non-CAT Sasria Major Losses", f"{he_total/non_cat_total*100:.1f}%")
        sc3.metric("2025 Fort Hare Student Riot Claim", "R409.6m")

        col_s1, col_s2 = st.columns(2, gap="large")
        with col_s1:
            with st.container(border=True):
                fig_sas = px.bar(
                    non_cat, x=non_cat["claim_amount_zar_not_inflated"] / 1e6, y="event",
                    color="is_student_protest", color_discrete_map={"yes": "#DC2626", "no": "#64748B"},
                    orientation="h",
                    labels={"x": "Claim Amount (ZAR Millions)", "y": "", "is_student_protest": "Student Protest"},
                    title="Top 10 Non-CAT Sasria Major Losses (1994–2025)",
                )
                fig_sas.update_layout(height=340, margin=dict(l=10, r=20, t=42, b=20))
                st.plotly_chart(fig_sas, use_container_width=True)
        with col_s2:
            with st.container(border=True):
                lr = sasria_view["annual_loss_ratios"]
                lr_ts = lr[lr["financial_period"] != "Including July event"].copy()
                lr_ts["ratio_pct"] = lr_ts["loss_ratio_original"].astype(str).str.replace("%", "", regex=False).str.replace(" ", "", regex=False).astype(float)
                fig_lr = px.line(
                    lr_ts, x="financial_period", y="ratio_pct", markers=True,
                    labels={"financial_period": "Financial Year", "ratio_pct": "Loss Ratio (%)"},
                    title="Sasria Annual Loss Ratio (2013–2026; July 2021 CAT excl.)",
                )
                fig_lr.update_traces(line_color="#2563EB", marker_color="#DC2626")
                fig_lr.update_layout(height=340, margin=dict(l=10, r=20, t=42, b=20))
                st.plotly_chart(fig_lr, use_container_width=True)

        if not sasria_view["coverage_benchmarks"].empty:
            with st.container(border=True):
                st.markdown("#### Institutional Asset Coverage & Support Benchmarks")
                st.dataframe(sasria_view["coverage_benchmarks"], use_container_width=True, hide_index=True)

        st.markdown(
            """
            <div style="text-align:right; margin-top:0.5rem;">
                <a class="sv-blue-btn" href="https://sasria.co.za/?p=169" target="_blank">
                    Visit Official Sasria Site: www.sasria.co.za ↗
                </a>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==============================================================================
# PAGE 5: LEARN HUB & PLATFORM REVIEWS (EDUCATION PILLAR)
# ==============================================================================
def render_learn_hub():
    st.markdown("### Learn Hub & Platform Reviews (Education & Cognitive Feedback Pillar)")
    learn_data = engine.get_learn_hub_data()

    if st.session_state.get("last_review_action"):
        st.success(st.session_state["last_review_action"])
        rb1, rb2 = st.columns([1.6, 1.0])
        if st.session_state.get("last_review_mailto"):
            rb1.markdown(
                f"<a class='sv-blue-btn' href='{st.session_state['last_review_mailto']}' target='_blank'>Send Review Email Directly to siyajndzobs@gmail.com ↗</a>",
                unsafe_allow_html=True,
            )
        if rb2.button("Clear Review Notice", key="clear_review_action"):
            st.session_state["last_review_action"] = None
            st.session_state["last_review_mailto"] = None
            st.rerun()

    st.markdown(
        """
        <div class="sv-firewall">
            <strong>Know Your Pathways &amp; Rights:</strong> Student Voice supports peaceful, lawful protest.
            Clear SLA timelines and transparent tracking prevent small administrative delays from escalating into costly academic disruption.
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_l1, c_l2 = st.columns(2, gap="large")
    with c_l1:
        with st.container(border=True):
            st.markdown("#### Where Each Query Goes, SRC Contact & Expected SLA")
            route_rows = [
                {
                    "Category": k,
                    "School Management Office": f"{v[1]} ({v[0]})",
                    "Assigned SRC Officer": v[2],
                    "External Body": v[4],
                    "SLA (Days)": v[5],
                }
                for k, v in engine.DEPARTMENT_ROUTING.items()
            ]
            st.dataframe(pd.DataFrame(route_rows), use_container_width=True, hide_index=True)

            st.markdown("#### Six-Stage Escalation Ladder vs. OECD/EU-VRi")
            st.dataframe(learn_data["ladder"][["framework", "stage_order", "stage_name", "definition"]], use_container_width=True, hide_index=True)

    with c_l2:
        with st.container(border=True):
            fmf_zar = learn_data["fmf_consequences"][learn_data["fmf_consequences"]["unit"] == "ZAR"].copy()
            fmf_top = fmf_zar.sort_values("value", ascending=True).tail(7)
            fig_fmf = px.bar(
                fmf_top, x=fmf_top["value"] / 1e9, y=fmf_top["measure"].str.slice(0, 44),
                orientation="h", labels={"x": "ZAR Billions", "y": ""},
                title="Verified #FeesMustFall Macro Costs (Commission Report)",
                color_discrete_sequence=["#2563EB"],
            )
            fig_fmf.update_layout(height=300, margin=dict(l=10, r=20, t=42, b=20))
            st.plotly_chart(fig_fmf, use_container_width=True)

            vandal = learn_data["vandalism_2020_21"].groupby("institution", as_index=False)["repair_cost_zar"].sum().sort_values("repair_cost_zar", ascending=True)
            fig_van = px.bar(
                vandal, x=vandal["repair_cost_zar"] / 1e6, y="institution", orientation="h",
                labels={"x": "Repair Cost (ZAR Millions)", "y": ""},
                title="2020–2021 Ministry Vandalism Repairs (Total = R32.79m)",
                color_discrete_sequence=["#D97706"],
            )
            fig_van.update_layout(height=280, margin=dict(l=10, r=20, t=42, b=20))
            st.plotly_chart(fig_van, use_container_width=True)

    with st.container(border=True):
        st.markdown("#### ★ Interactive Platform Reviews & User Experience Feedback")
        cur_reviews = st.session_state["reviews_df"]
        avg_rating = float(cur_reviews["rating"].mean()) if len(cur_reviews) else 0.0
        rv1, rv2 = st.columns([1.15, 1.0], gap="large")
        with rv1:
            st.metric("Average Pilot Usability Rating", f"{avg_rating:.1f} / 5.0 ★", f"{len(cur_reviews)} reviews recorded")
            st.download_button(
                "Download Recorded Reviews Dataset (.csv)",
                data=cur_reviews.to_csv(index=False).encode("utf-8"),
                file_name="student_voice_platform_reviews.csv",
                mime="text/csv",
                use_container_width=True,
                key="dl_reviews_csv",
            )
            for _, rv in cur_reviews.head(5).iterrows():
                stars = "★" * int(rv["rating"]) + "☆" * (5 - int(rv["rating"]))
                st.markdown(
                    f"""
                    <div class="sv-review-card">
                        <div style="font-weight:700; color:#0F172A; font-size:0.9rem;">
                            {stars} &nbsp;·&nbsp; {rv['reviewer_role']} ({rv['institution_name']})
                        </div>
                        <div style="font-size:0.84rem; color:#334155; margin-top:0.25rem;">
                            {rv['comment']}
                        </div>
                        <div style="font-size:0.75rem; color:#64748B; margin-top:0.25rem;">
                            Usability: {rv['ease_of_use']} · {rv['date_submitted']} · Email: {rv.get('email_dispatch_status', 'Recorded')}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        with rv2:
            st.markdown("**Submit Your Platform Feedback (Recorded to Dataset & Routed to `siyajndzobs@gmail.com`)**")
            rev_inst = st.selectbox(
                "Institution",
                options=sorted(scoped_sites["institution_name"].unique().tolist()),
                key="rev_inst",
            )
            rev_role = st.text_input("Your Role (e.g., SPU Student, SRC Member, Staff)", placeholder="SPU Student / NC TVET Student", key="rev_role")
            rev_stars = st.slider("Overall Platform Rating (1 = Poor, 5 = Excellent)", 1, 5, 5, key="rev_stars")
            rev_ease = st.radio("Was navigation & confirmation feedback clear?", ["Clear & Easy", "Needs Minor Guidance", "Confusing"], horizontal=True, key="rev_ease")
            rev_comment = st.text_area("What worked well or what should we improve?", placeholder="Share feedback on clarity, confirmation receipts, SLA timelines, or charts...", height=95, key="rev_comment")
            if st.button("Submit Platform Review", type="primary", use_container_width=True, key="btn_submit_review"):
                if not rev_comment.strip():
                    st.error("Please write a short feedback comment before submitting.")
                else:
                    smtp_pw = None
                    smtp_sender = None
                    try:
                        smtp_pw = st.secrets.get("SMTP_PASSWORD")
                        smtp_sender = st.secrets.get("SMTP_SENDER")
                    except Exception:
                        pass
                    updated_rv, new_rv, sent_ok, dispatch_msg, mailto_url = engine.save_review(
                        reviewer_role=rev_role,
                        institution_name=rev_inst,
                        rating=rev_stars,
                        ease_of_use=rev_ease,
                        comment=rev_comment,
                        smtp_password=smtp_pw,
                        smtp_sender=smtp_sender,
                    )
                    st.session_state["reviews_df"] = updated_rv
                    st.session_state["last_review_mailto"] = None if sent_ok else mailto_url
                    st.session_state["last_review_action"] = (
                        f"Review {new_rv['review_id']} ({rev_stars}★ for {rev_inst}) recorded to platform_reviews.csv/.json! "
                        f"Email to siyajndzobs@gmail.com: {dispatch_msg}"
                    )
                    st.toast("Platform review saved")
                    st.rerun()


# ==============================================================================
# PAGE 6: ADMIN PORTAL (PROVINCIAL SCALING & SIGNED-UP INSTITUTIONS)
# ==============================================================================
def render_admin_portal():
    st.markdown("### Platform Administration & Provincial Scaling Console")
    st.caption("Authorized Team OptiMinds administrators manage signed-up pilot institutions and onboard additional South African provinces for national scaling.")

    if st.session_state.get("last_admin_action"):
        st.success(st.session_state["last_admin_action"])
        if st.button("Clear Admin Notice", key="clear_admin_action"):
            st.session_state["last_admin_action"] = None
            st.rerun()

    adm_user = st.session_state.get("admin_user")
    if not adm_user:
        _, login_col, _ = st.columns([0.8, 1.4, 0.8])
        with login_col:
            with st.container(border=True):
                st.markdown("#### Administrator Sign-In (Team OptiMinds)")
                st.caption("Authorized handles: **Des**, **Siya**, **Hlogi**, **Sima**")
                with st.form("admin_login_form", clear_on_submit=False):
                    u_in = st.text_input("Username", placeholder="Des / Siya / Hlogi / Sima", key="adm_username_in")
                    p_in = st.text_input("Password", type="password", placeholder="Enter team passcode", key="adm_password_in")
                    login_sub = st.form_submit_button("Sign In to Admin Console", type="primary", use_container_width=True)
                if login_sub:
                    res = engine.authenticate_admin(u_in, p_in)
                    if res["authenticated"]:
                        st.session_state["admin_user"] = res
                        st.session_state["last_admin_action"] = f"Signed in as {res['username']} ({res['full_name']}). Welcome to the Provincial Scaling Console."
                        st.toast(f"Welcome, {res['username']}")
                        st.rerun()
                    else:
                        st.error("Invalid username or password. Please verify one of the authorized handles (Des, Siya, Hlogi, Sima) and passcode.")
        return

    # Logged-in Admin Session Header
    bar_l, bar_r = st.columns([3.5, 1.0], vertical_alignment="center")
    with bar_l:
        st.info(f"**Authenticated Admin:** {adm_user['full_name']} (`{adm_user['username']}`) · Role: {adm_user['role']}")
    with bar_r:
        if st.button("Sign Out", use_container_width=True, key="btn_admin_logout"):
            st.session_state["admin_user"] = None
            st.session_state["last_admin_action"] = None
            st.rerun()

    cur_onboarded = st.session_state["onboarded_df"]
    ak1, ak2, ak3, ak4 = st.columns(4)
    ak1.metric("Signed-Up Sites / Campuses", int(len(cur_onboarded)))
    ak2.metric("Active Provinces", int(cur_onboarded["province"].nunique()) if len(cur_onboarded) else 0)
    ak3.metric("Universities Signed Up", int((cur_onboarded["sector"] == "University").sum()) if len(cur_onboarded) else 0)
    ak4.metric("TVET / Other Sites", int((cur_onboarded["sector"] != "University").sum()) if len(cur_onboarded) else 0)

    tab_reg, tab_scale = st.tabs([
        f"Existing Signed-Up Institutions ({len(cur_onboarded)})",
        "Add New Province / Institutions for Scaling",
    ])

    with tab_reg:
        with st.container(border=True):
            st.markdown("#### Signed-Up Institutions & Rollout Registry")
            st.caption("Starts strictly with the 6 Northern Cape Pilot sites. Newly added provinces & institutions appear here immediately and unlock in Platform Scope controls.")
            prov_filter = st.multiselect(
                "Filter Signed-Up Registry by Province",
                options=sorted(cur_onboarded["province"].unique().tolist()),
                default=sorted(cur_onboarded["province"].unique().tolist()),
                key="adm_reg_prov_filter",
            )
            shown_reg = cur_onboarded[cur_onboarded["province"].isin(prov_filter)].copy()
            st.dataframe(
                shown_reg[[
                    "site_id", "province", "institution_name", "campus_or_site_name",
                    "sector", "rollout_stage", "onboarded_by", "onboarded_date",
                ]],
                use_container_width=True,
                hide_index=True,
            )

            non_core = cur_onboarded[~cur_onboarded["is_core_pilot"].fillna(False)]
            if len(non_core) > 0:
                st.markdown("##### Offboard a Scaled Institution")
                rm_cols = st.columns([2.2, 1.0], vertical_alignment="bottom")
                with rm_cols[0]:
                    rm_sid = st.selectbox(
                        "Select Scaled Site to Remove (Core Northern Cape Pilot sites are protected):",
                        options=non_core["site_id"].tolist(),
                        format_func=lambda sid: f"{sid} — {non_core.loc[non_core['site_id']==sid, 'institution_name'].iloc[0]} ({non_core.loc[non_core['site_id']==sid, 'province'].iloc[0]})",
                        key="adm_remove_sid",
                    )
                with rm_cols[1]:
                    if st.button("Remove Scaled Site", use_container_width=True, key="btn_remove_scaled"):
                        upd_df, ok = engine.remove_signed_up_institution(rm_sid)
                        if ok:
                            st.session_state["onboarded_df"] = upd_df
                            st.session_state["last_admin_action"] = f"Removed scaled institution {rm_sid} from active registry."
                            st.rerun()

    with tab_scale:
        c_cat, c_cust = st.columns(2, gap="large")
        already_ids = set(cur_onboarded["site_id"].astype(str).tolist())

        with c_cat:
            with st.container(border=True):
                st.markdown("#### Option A · Scale from Verified 170-Site National Registry")
                st.caption("Select a South African province to view un-onboarded universities or TVET colleges ready to join Student Voice.")
                all_provs = sorted(inst_priors["province"].dropna().unique().tolist())
                sel_prov = st.selectbox("Target Province for Scaling", options=all_provs, index=all_provs.index("Western Cape") if "Western Cape" in all_provs else 0, key="adm_scale_prov")
                avail_prov_df = inst_priors[(inst_priors["province"] == sel_prov) & (~inst_priors["site_id"].isin(already_ids))].copy()

                if len(avail_prov_df) == 0:
                    st.info(f"All verified institutions listed under **{sel_prov}** are already signed up!")
                else:
                    avail_labels = {
                        r["site_id"]: f"{r['institution_name']} — {r['campus_or_site_name']} ({r['sector']})"
                        for _, r in avail_prov_df.iterrows()
                    }
                    label_to_sid = {v: k for k, v in avail_labels.items()}
                    chosen_raw = st.multiselect(
                        f"Select Institutions / Campuses in {sel_prov} ({len(avail_prov_df)} available)",
                        options=list(avail_labels.keys()),
                        format_func=lambda k: avail_labels.get(k, str(k)),
                        key="adm_scale_multiselect",
                    )
                    chosen_sids = [label_to_sid.get(x, x) for x in chosen_raw if x in avail_labels or x in label_to_sid]
                    src_lead_in = st.text_input("SRC Provincial Liaison Contact", value=f"SRC Liaison Officer ({sel_prov})", key="adm_cat_src")
                    mgmt_lead_in = st.text_input("Institutional Management Lead", value="Director: Student Affairs & Risk", key="adm_cat_mgmt")
                    rollout_in = st.selectbox("Scaling Wave / Phase", ["Phase 2 Provincial Scaling", "Phase 3 National Rollout", "Pilot Expansion"], key="adm_cat_phase")

                    if st.button("Onboard Selected Institutions", type="primary", use_container_width=True, key="btn_add_catalog_sites"):
                        if not chosen_sids:
                            st.error("Please choose at least one institution or campus to onboard.")
                        else:
                            to_add = []
                            for sid in chosen_sids:
                                match_rows = avail_prov_df[avail_prov_df["site_id"] == sid]
                                if len(match_rows) == 0:
                                    continue
                                row = match_rows.iloc[0]
                                to_add.append({
                                    "site_id": str(row["site_id"]),
                                    "institution_name": str(row["institution_name"]),
                                    "campus_or_site_name": str(row["campus_or_site_name"]),
                                    "sector": str(row["sector"]),
                                    "province": str(row["province"]),
                                    "enrolment_2014": float(row["enrolment_2014"]) if pd.notna(row["enrolment_2014"]) else 5000.0,
                                    "rollout_stage": rollout_in,
                                    "src_lead": src_lead_in,
                                    "mgmt_lead": mgmt_lead_in,
                                })
                            upd_df, added_cnt = engine.add_signed_up_institutions(to_add, onboarded_by=adm_user["username"])
                            st.session_state["onboarded_df"] = upd_df
                            st.session_state["last_admin_action"] = (
                                f"Onboarded {added_cnt} new site(s) in {sel_prov} (Signed in as {adm_user['username']}). "
                                f"Total signed-up institutions: {len(upd_df)}."
                            )
                            st.toast(f"Onboarded {added_cnt} {sel_prov} site(s)")
                            st.rerun()

        with c_cust:
            with st.container(border=True):
                st.markdown("#### Option B · Register New Province / Custom Institution")
                st.caption("Use this when adding a new campus, TVET site, or provincial partner outside the historical 2014 registry.")
                cust_prov = st.selectbox("Province", options=engine.SA_PROVINCES, index=3, key="adm_cust_prov")
                cust_inst = st.text_input("Institution Name", placeholder="e.g., University of Mpumalanga / Gauteng Central TVET", key="adm_cust_inst")
                cust_camp = st.text_input("Campus / Site Name", placeholder="e.g., Mbombela Main Campus", key="adm_cust_camp")
                cc1, cc2 = st.columns(2)
                with cc1:
                    cust_sector = st.selectbox("Sector", ["University", "TVET", "Private HEI / CET"], key="adm_cust_sector")
                with cc2:
                    cust_enr = st.number_input("Estimated Students", min_value=100, max_value=400000, value=6000, step=500, key="adm_cust_enr")

                if st.button("Register & Scale New Institution", use_container_width=True, key="btn_add_custom_site"):
                    if not cust_inst.strip() or not cust_camp.strip():
                        st.error("Please enter both Institution Name and Campus / Site Name.")
                    else:
                        custom_nums = [
                            int(str(s).replace("SCALED_", ""))
                            for s in cur_onboarded["site_id"].tolist()
                            if str(s).startswith("SCALED_") and str(s).replace("SCALED_", "").isdigit()
                        ]
                        next_sc = (max(custom_nums) + 1) if custom_nums else 1
                        new_sid = f"SCALED_{next_sc:03d}"
                        upd_df, added_cnt = engine.add_signed_up_institutions(
                            [{
                                "site_id": new_sid,
                                "institution_name": cust_inst.strip(),
                                "campus_or_site_name": cust_camp.strip(),
                                "sector": cust_sector,
                                "province": cust_prov,
                                "enrolment_2014": float(cust_enr),
                                "rollout_stage": f"Custom Provincial Scaling ({cust_prov})",
                                "src_lead": f"SRC Campus Liaison ({cust_inst.strip()})",
                                "mgmt_lead": "Director: Student Affairs",
                            }],
                            onboarded_by=adm_user["username"],
                        )
                        st.session_state["onboarded_df"] = upd_df
                        st.session_state["last_admin_action"] = (
                            f"Registered {new_sid}: {cust_inst.strip()} — {cust_camp.strip()} ({cust_prov}) "
                            f"by Admin {adm_user['username']}. Total signed-up sites: {len(upd_df)}."
                        )
                        st.toast(f"Registered {cust_inst.strip()} ({cust_prov})")
                        st.rerun()


# ==============================================================================
# ROUTER
# ==============================================================================
page = st.session_state["active_page"]
if page == "Overview":
    render_overview_page()
elif page == "Student Portal":
    render_student_portal()
elif page == "SRC Queue":
    render_src_queue()
elif page == "Management Dashboard":
    render_management_dashboard()
elif page == "Learn Hub":
    render_learn_hub()
elif page == "Admin Console":
    render_admin_portal()
