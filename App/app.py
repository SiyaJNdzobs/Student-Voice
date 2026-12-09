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
    .block-container {
        max-width: 1280px;
        padding-top: 1.1rem;
        padding-bottom: 1.5rem;
    }
    /* Hide default Streamlit chrome clutter while keeping sidebar toggle reachable */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .sv-card {
        background: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .sv-portal-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 0.95rem 1.05rem;
        min-height: 112px;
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
        font-size: 0.83rem;
        color: #4B5563;
        line-height: 1.38;
    }
    .sv-pill-live {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 999px;
        padding: 0.42rem 0.85rem;
        font-size: 0.82rem;
        font-weight: 600;
        color: #334155;
        white-space: nowrap;
    }
    .sv-dot-green {
        width: 8px; height: 8px; border-radius: 50%;
        background-color: #10B981; display: inline-block;
    }
    .sv-blue-btn {
        display: inline-block;
        background-color: #2563EB;
        color: #FFFFFF !important;
        text-decoration: none !important;
        font-weight: 600;
        font-size: 0.88rem;
        padding: 0.58rem 1.15rem;
        border-radius: 8px;
        border: 1px solid #1D4ED8;
        box-shadow: 0 1px 2px rgba(37, 99, 235, 0.25);
        white-space: nowrap;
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
        font-size: 0.82rem;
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
if "ew_overrides" not in st.session_state:
    st.session_state["ew_overrides"] = {}
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Overview"

tickets_df = st.session_state["tickets_df"]
inst_priors = artifacts["inst_priors"]
cal_weights = artifacts["cal_weights"]
eval_summary = artifacts["eval_summary"]

# ==============================================================================
# OPTIONAL COLLAPSED SIDEBAR: PILOT FILTER & ACADEMIC MONTH CONTEXT
# ==============================================================================
with st.sidebar:
    st.markdown("### Platform Context & Controls")
    scope_mode = st.radio(
        "Institutional Scope",
        ["Northern Cape Pilot (SPU + NC TVETs)", "All 170 National Sites (26 Univ + 50 TVET)"],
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
    st.caption("Demo ledger uses illustrative pilot cases alongside verified `Data/Merged/` & `Models/` artifacts.")

if scope_mode.startswith("Northern Cape"):
    scoped_sites = inst_priors[
        (inst_priors["province"] == "Northern Cape") | (inst_priors["institution_name"].str.contains("Northern Cape", case=False))
    ].copy()
else:
    scoped_sites = inst_priors.copy()

scorecard_all = engine.build_campus_scorecard_table(
    artifacts=artifacts,
    tickets_df=tickets_df,
    selected_month=selected_month,
    operational_overrides=st.session_state["ew_overrides"],
)
scorecard_scoped = scorecard_all[scorecard_all["site_id"].isin(scoped_sites["site_id"])].copy()

# ==============================================================================
# TOP HEADER BAR (Matches Mockup; Top Sasria Link Removed as Instructed)
# ==============================================================================
h_left, h_btn, h_pill = st.columns([3.8, 1.35, 1.85], vertical_alignment="center")
with h_left:
    st.markdown(
        """
        <div style="display:flex; align-items:center; gap:12px;">
            <div style="width:40px; height:40px; border-radius:10px; background:#EFF6FF; border:1px solid #BFDBFE; display:flex; align-items:center; justify-content:center; font-weight:800; color:#1E3A8A; font-size:1.05rem;">
                SV
            </div>
            <div>
                <div style="font-size:1.35rem; font-weight:800; color:#0F172A; line-height:1.1;">Student Voice</div>
                <div style="font-size:0.84rem; color:#475569;">Higher Education Stability &amp; Risk Platform</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with h_btn:
    if st.button("★  Platform Reviews & Learn Hub", use_container_width=True, key="nav_reviews"):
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
            if st.button("Access Student Portal →", type="primary", use_container_width=True, key="btn_portal_student"):
                st.session_state["active_page"] = "Student Portal"
                st.rerun()

    with pc2:
        with st.container(border=True):
            st.markdown("**Enter SRC / Handler Queue**")
            st.caption("Manage campus grievances, triage priority tickets, and coordinate external agency escalations.")
            if st.button("Access Queue →", use_container_width=True, key="btn_portal_src"):
                st.session_state["active_page"] = "SRC Queue"
                st.rerun()

    with pc3:
        with st.container(border=True):
            st.markdown("**Enter Management Dashboard**")
            st.caption("Access 6-driver campus risk scorecard, early-intervention triggers, and Sasria resilience hub.")
            if st.button("Access Dashboard →", type="secondary", use_container_width=True, key="btn_portal_mgmt"):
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
    st.caption("Aggregated verified empirical data: infrastructure destruction, student protest dynamics, and early-intervention modeling (2005–2026)")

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
                dict(x=2013, y=4.11, text="<b>Pre-FMF Peak (2013): R4.1M</b>", xanchor="center", yanchor="bottom", ay=-16, ax=-24, showarrow=False, font=dict(size=9.5, color="#475569")),
                dict(x=2015, y=300.3, text="<b>2015/16: R300.3M</b>", xanchor="right", yanchor="bottom", ay=-12, ax=-6, showarrow=False, font=dict(size=10.0, color="#0F172A")),
                dict(x=2016, y=786.0, text="<b>FMF 2015–18: R786.0M</b>", xanchor="center", yanchor="bottom", ay=-12, showarrow=False, font=dict(size=10.2, color="#0F172A")),
                dict(x=2021, y=32.8, text="<b>2020–21 Repairs: R32.8M</b>", xanchor="center", yanchor="bottom", ay=-14, showarrow=False, font=dict(size=10.0, color="#0F172A")),
                dict(x=2025, y=375.0, text="<b>2025 Fort Hare: R250M–R500M</b>", xanchor="right", yanchor="bottom", ay=-12, showarrow=False, font=dict(size=10.0, color="#DC2626")),
            ]
            fig1.update_layout(
                height=315,
                margin=dict(l=12, r=18, t=12, b=10),
                plot_bgcolor="white",
                paper_bgcolor="white",
                xaxis=dict(tickmode="linear", dtick=2, range=[1999.5, 2026.5], gridcolor="#F1F5F9", title=""),
                yaxis=dict(range=[-15, 895], tickprefix="R", ticksuffix="M", gridcolor="#F1F5F9", title=""),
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
                <div class="sv-kpi-desc">57.1% of coded demands &amp; incidents stem from Funding/NSFAS delays (28.6%) and Fee/Debt disputes (28.6%)—requiring cross-agency tracking.</div>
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
            fig2.add_vrect(x0=0.5, x1=2.5, fillcolor="rgba(37, 99, 235, 0.08)", line_width=0, annotation_text="Registration (38.5%)", annotation_position="top left")
            fig2.add_vrect(x0=7.5, x1=9.5, fillcolor="rgba(217, 119, 6, 0.09)", line_width=0, annotation_text="Pre-Exam / Fees (46.2%)", annotation_position="top right")
            fig2.add_trace(go.Bar(x=seas_df["Month"], y=seas_df["All SA Unrest (%)"], name="All SA Unrest (%)", marker_color="#CBD5E1"))
            fig2.add_trace(go.Bar(x=seas_df["Month"], y=seas_df["Education Protests (%)"], name="Education Protests (%, n=13)", marker_color="#2563EB"))
            fig2.update_layout(
                barmode="group",
                height=290,
                margin=dict(l=10, r=10, t=20, b=10),
                plot_bgcolor="white",
                paper_bgcolor="white",
                yaxis=dict(range=[0, 38], ticksuffix="%", gridcolor="#F1F5F9", title=""),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0),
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

    # Bottom Core Sasria Resilience Context Card (With BLUE button matching top button!)
    with st.container(border=True):
        st.markdown("#### Sasria Resilience Context — Special-Risk Exposure & Coverage Framework")
        s1, s2, s3, s4 = st.columns([1.2, 1.2, 1.2, 1.05], vertical_alignment="center")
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
                <div style="text-align:right;">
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
    st.markdown("### Student Portal — Submit Query, Petition & Track Resolution")
    st.caption("Every submission receives an automated tracking ID, assigned handler & deputy, SLA deadline, and Stage 1–6 ladder placement.")

    col_form, col_preview = st.columns([1.25, 1.0], gap="large")
    with col_form:
        with st.container(border=True):
            site_labels = {
                r["site_id"]: f"{r['institution_name']} — {r['campus_or_site_name']} ({r['sector']})"
                for _, r in scoped_sites.iterrows()
            }
            chosen_site_id = st.selectbox("Select Campus / TVET College", options=list(site_labels.keys()), format_func=lambda k: site_labels[k])
            sub_type = st.radio("Submission Type", ["Private Query", "Collective Petition"], horizontal=True)
            q_text = st.text_area(
                "Describe your query or grievance clearly",
                placeholder="Example: NSFAS meal and book allowances for February have not been paid yet, affecting registration...",
                height=110,
            )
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
            p_col1, p_col2 = st.columns(2)
            p_col1.metric("Suggested Category", preview["predicted_category"])
            p_col2.metric("TF-IDF Confidence", f"{preview['tfidf_confidence']*100:.1f}%")
            p_col3, p_col4 = st.columns(2)
            p_col3.metric("External Agency Tag", preview["external_agency_tag"])
            p_col4.metric("Priority Score", f"{preview['priority_score']}/100 ({preview['priority_label']})")
            st.info(
                f"**Assigned Office:** {preview['assigned_department']}  \n"
                f"**Deputy:** {preview['assigned_deputy']} | **SLA Target:** {preview['sla_days']} days  \n"
                f"**Escalation Ladder:** {preview['escalation_stage_label']}"
            )
            if preview["needs_human_review"]:
                st.warning("Confidence < 65%: Flagged for Handler Review (Domain-Lexicon Fallback applied).")

    if submitted:
        if not q_text.strip():
            st.error("Please enter a grievance description before submitting.")
        else:
            site_row = inst_priors[inst_priors["site_id"] == chosen_site_id].iloc[0]
            new_id = f"SV-2026-{len(tickets_df) + 101:04d}"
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
            engine.save_tickets(updated)
            st.success(f"Ticket **{new_id}** logged! Assigned to **{preview['assigned_department']}** (SLA: {preview['sla_days']} days).")
            st.rerun()

    with st.container(border=True):
        st.markdown("#### Live Grievance & Petition Status Tracker")
        disp_cols = [
            "ticket_id", "institution_name", "campus_name", "submission_type",
            "predicted_category", "external_agency_tag", "priority_score",
            "escalation_stage_label", "status", "days_open", "sla_days", "contested_by_student",
        ]
        st.dataframe(tickets_df[disp_cols], use_container_width=True, hide_index=True)

        c_sel, c_btn = st.columns([2.2, 1], vertical_alignment="bottom")
        with c_sel:
            contest_id = st.selectbox("Contest automated classification for Ticket ID:", options=tickets_df["ticket_id"].tolist())
        with c_btn:
            if st.button("Flag Classification for Review", use_container_width=True):
                tickets_df.loc[tickets_df["ticket_id"] == contest_id, "contested_by_student"] = True
                tickets_df.loc[tickets_df["ticket_id"] == contest_id, "needs_human_review"] = True
                st.session_state["tickets_df"] = tickets_df
                engine.save_tickets(tickets_df)
                st.rerun()


# ==============================================================================
# PAGE 3: SRC & HANDLER QUEUE
# ==============================================================================
def render_src_queue():
    st.markdown("### SRC & Handler Queue — SLA Triage & Retraining Feedback")
    st.caption("Never shared with campus security, brokers, or insurers. Handlers confirm classifications and log corrections for scheduled pilot retraining.")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Open Tickets", int((tickets_df["status"] != "Resolved").sum()))
    k2.metric("Overdue (>7 Days Open)", int((tickets_df["days_open"] >= 7).sum()))
    k3.metric("External Agency Bottlenecks", int((tickets_df["external_agency_tag"] != "None").sum()))
    k4.metric("Needs Handler Review", int(tickets_df["needs_human_review"].sum()))

    with st.container(border=True):
        ext_filter = st.multiselect(
            "Filter by External Agency Dependency",
            options=sorted(tickets_df["external_agency_tag"].unique().tolist()),
            default=sorted(tickets_df["external_agency_tag"].unique().tolist()),
        )
        queue_df = tickets_df[tickets_df["external_agency_tag"].isin(ext_filter)].sort_values(
            ["priority_score", "days_open"], ascending=[False, False]
        )
        st.dataframe(
            queue_df[[
                "ticket_id", "institution_name", "predicted_category", "tfidf_confidence",
                "needs_human_review", "external_agency_tag", "priority_score", "days_open",
                "assigned_department", "status", "handler_confirmed",
            ]],
            use_container_width=True,
            hide_index=True,
        )

    with st.container(border=True):
        st.markdown("#### Handler Confirmation & Retraining Feedback (`Monitoring/handler_corrections_log.csv`)")
        col_h1, col_h2, col_h3 = st.columns(3)
        with col_h1:
            edit_id = st.selectbox("Select Ticket to Review / Update", options=tickets_df["ticket_id"].tolist(), key="src_edit_id")
            cur_row = tickets_df[tickets_df["ticket_id"] == edit_id].iloc[0]
        with col_h2:
            cats = artifacts["lex_rules"]["categories"]
            new_cat = st.selectbox("Confirm / Correct Category", options=cats, index=cats.index(cur_row["predicted_category"]) if cur_row["predicted_category"] in cats else 0)
        with col_h3:
            statuses = ["Submitted (Awaiting Handler)", "Assigned to Handler", "In Review", "In Progress (External NSFAS)", "Overdue / Escalated", "Resolved"]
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
            tickets_df.loc[idx_mask, "predicted_category"] = new_cat
            tickets_df.loc[idx_mask, "status"] = new_status
            tickets_df.loc[idx_mask, "handler_confirmed"] = True
            tickets_df.loc[idx_mask, "needs_human_review"] = False
            tickets_df.loc[idx_mask, "last_updated"] = datetime.now().strftime("%Y-%m-%d")
            st.session_state["tickets_df"] = tickets_df
            engine.save_tickets(tickets_df)
            monitoring_utils.snapshot_drift_audit(REPO_ROOT, tickets_df, scorecard_all)
            st.success(f"Updated **{edit_id}** and logged de-identified audit record.")
            st.rerun()

        corr_log = monitoring_utils.load_handler_corrections(REPO_ROOT)
        if len(corr_log) > 0:
            with st.expander(f"View Logged Handler Corrections ({len(corr_log)} entries)"):
                st.dataframe(corr_log.tail(10), use_container_width=True, hide_index=True)


# ==============================================================================
# PAGE 4: MANAGEMENT DASHBOARD (6-DRIVER SCORECARD + CORE SASRIA HUB)
# ==============================================================================
def render_management_dashboard():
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

                if st.button("Apply Live Simulation to Campus Scorecard", type="primary", use_container_width=True):
                    st.session_state["ew_overrides"][sel_sid] = {
                        "funding_delay_rate": sim_delay,
                        "financial_exclusion_rate": sim_excl,
                        "service_complaint_rate": 0.015,
                        "grievances_per_1k_students": sim_griev,
                        "prior_protests_3m": sim_prior,
                    }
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
    st.markdown("### Learn Hub & Platform Transparency (Education Pillar)")
    learn_data = engine.get_learn_hub_data()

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
            st.markdown("#### Where Each Query Goes & Expected SLA")
            route_rows = [
                {"Category": k, "Responsible Office": v[0], "External Body": v[2], "Target SLA (Days)": v[3]}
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
