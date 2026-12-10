"""
Core backend engine for the Student-Voice application.
Loads trained artifacts from Models/, 170-site institutional priors from Data/Clean/Features/,
and verified empirical evidence from Data/Merged/.
Enforces strict isolation between student grievance records and the Sasria Resilience Hub.
"""

from datetime import datetime, timedelta
from email.message import EmailMessage
import json
import os
from pathlib import Path
import re
import smtplib
from typing import Any
from urllib.parse import quote

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from Monitoring import monitoring_utils


REPO_ROOT = Path(__file__).resolve().parent.parent
MERGED_DIR = REPO_ROOT / "Data" / "Merged"
FE_DIR = REPO_ROOT / "Data" / "Clean" / "Features"
MODELS_DIR = REPO_ROOT / "Models"
APP_DATA_DIR = Path(__file__).resolve().parent / "data"
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
TICKETS_PATH = APP_DATA_DIR / "pilot_tickets.json"
REVIEWS_PATH = APP_DATA_DIR / "platform_reviews.json"
REVIEWS_CSV_PATH = APP_DATA_DIR / "platform_reviews.csv"
REVIEW_RECIPIENT_EMAIL = "siyajndzobs@gmail.com"

NORTHERN_CAPE_PILOT_SITE_IDS = {"CAM_026", "CAM_040", "CAM_049", "CAM_092", "TVET_031", "TVET_032"}

DEPARTMENT_ROUTING = {
    "Funding": (
        "Financial Aid & NSFAS Liaison Office",
        "Deputy Director: Bursaries & Financial Aid",
        "SRC Financial Aid & Bursaries Officer",
        "CFO / Director: Student Finance",
        "NSFAS",
        3,
    ),
    "Student Debt": (
        "Student Accounts & Fee Clearance Unit",
        "Senior Finance Officer (Fee Clearance)",
        "SRC Treasurer & Debt Relief Officer",
        "Chief Financial Officer",
        "None",
        4,
    ),
    "Accommodation": (
        "Residence Life & Campus Housing",
        "Facilities & Housing Deputy",
        "SRC Residence & Campus Welfare Officer",
        "Director: Student Affairs & Operations",
        "None",
        3,
    ),
    "Food Support": (
        "Student Wellness & Nutrition Desk",
        "Student Support & Wellness Officer",
        "SRC Health & Wellness Officer",
        "Dean / Director: Student Support",
        "None",
        2,
    ),
    "Academic Access": (
        "Academic Registry & Faculty Deans",
        "Deputy Registrar: Academic",
        "SRC Academic & Transformation Officer",
        "Registrar & Vice-Principal Academic",
        "DHET",
        4,
    ),
    "Campus Services": (
        "Campus Operations, Estates & ICT",
        "Operations & Estates Supervisor",
        "SRC Campus Facilities & Safety Officer",
        "Senior Director: Infrastructure & ICT",
        "Municipality",
        3,
    ),
    "Communication": (
        "Office of Student Affairs & Governance",
        "Management Governance Liaison",
        "SRC General Secretary & Campus Liaison",
        "Dean of Students / Institutional Registrar",
        "None",
        2,
    ),
}

ESCALATION_LADDER_STAGES = {
    1: "Stage 1: Individual query",
    2: "Stage 2: Unresolved or repeated",
    3: "Stage 3: Memorandum with signatures",
    4: "Stage 4: Public ultimatum or statement",
    5: "Stage 5: Organised action",
    6: "Stage 6: Property damage",
}


def load_artifacts() -> dict[str, Any]:
    """Load verified feature priors, calendar weights, models, and evaluation metrics."""
    inst_priors = pd.read_csv(FE_DIR / "fe_institution_priors.csv")
    nc_mask = (
        inst_priors["site_id"].isin(NORTHERN_CAPE_PILOT_SITE_IDS)
        | inst_priors["institution_name"].astype(str).str.contains("Northern Cape|Sol Plaatje", case=False, na=False)
    )
    inst_priors.loc[nc_mask, "province"] = "Northern Cape"
    inst_priors["is_pilot_northern_cape"] = inst_priors["province"] == "Northern Cape"
    cal_weights = pd.read_csv(FE_DIR / "fe_calendar_stress_weights.csv")
    query_pipe = joblib.load(MODELS_DIR / "query_category_pipeline.joblib")
    lex_rules = json.loads((MODELS_DIR / "query_lexicon_rules.json").read_text(encoding="utf-8"))
    scorecard_cfg = json.loads((MODELS_DIR / "early_warning_scorecard_config.json").read_text(encoding="utf-8"))
    logreg_pipe = joblib.load(MODELS_DIR / "early_warning_logreg_pipeline.joblib")
    eval_summary = json.loads((MODELS_DIR / "evaluation_summary.json").read_text(encoding="utf-8"))

    return {
        "inst_priors": inst_priors,
        "cal_weights": cal_weights,
        "query_pipe": query_pipe,
        "lex_rules": lex_rules,
        "scorecard_cfg": scorecard_cfg,
        "logreg_pipe": logreg_pipe,
        "eval_summary": eval_summary,
    }


def extract_query_lexicon_features(text: str, lex_rules: dict[str, Any]) -> dict[str, Any]:
    """Extract zero-leakage clean text, domain keyword flags, external hint, and urgency tone."""
    clean_text = re.sub(r"(?i)^simulated\s*:\s*", "", str(text or "")).strip()
    clean_text = re.sub(r"\s+", " ", clean_text)
    low = clean_text.lower()

    col_map = {
        "Funding": "kw_funding",
        "Student Debt": "kw_student_debt",
        "Accommodation": "kw_accommodation",
        "Food Support": "kw_food_support",
        "Academic Access": "kw_academic_access",
        "Campus Services": "kw_campus_services",
        "Communication": "kw_communication",
    }
    feats: dict[str, Any] = {"clean_text": clean_text}
    for cat, col in col_map.items():
        pat = lex_rules["keyword_patterns"][cat]
        feats[col] = int(bool(re.search(pat, low)))

    ext_pat = lex_rules["external_agency_pattern"]
    feats["external_agency_hint"] = int(bool(re.search(ext_pat, low)))
    urgency_rx = re.compile(
        r"\b(urgent|excluded|exclusion|eviction|affected daily|backlog|delay|delayed|unanswered|blocked|barricade|strike|arson|critical|crisis|cut off)\b"
    )
    feats["urgency_tone_hits"] = len(urgency_rx.findall(low))
    return feats


def classify_query(
    text: str,
    artifacts: dict[str, Any],
    is_collective: bool = False,
    students_affected: int = 1,
    previous_reports: int = 0,
    days_open: int = 0,
    month: int = 2,
    petition_signatures: int = 1,
) -> dict[str, Any]:
    """
    Run the Stage 4-5 Query-Level Hybrid Classifier + SLA Priority Rules.
    Falls back to Domain Lexicon when TF-IDF top probability < 0.65 and flags for handler review.
    """
    lex_rules = artifacts["lex_rules"]
    query_pipe = artifacts["query_pipe"]
    cal_df = artifacts["cal_weights"]
    cal_map = dict(zip(cal_df["month"], cal_df["calendar_stress_weight"]))

    feats = extract_query_lexicon_features(text, lex_rules)
    kw_cols = [
        "kw_funding", "kw_student_debt", "kw_accommodation", "kw_food_support",
        "kw_academic_access", "kw_campus_services", "kw_communication",
        "external_agency_hint", "urgency_tone_hits",
    ]
    x_df = pd.DataFrame([{"clean_text": feats["clean_text"], **{c: feats[c] for c in kw_cols}}])

    probs = query_pipe.predict_proba(x_df)[0]
    classes = list(query_pipe.classes_)
    top_idx = int(np.argmax(probs))
    tfidf_cat = classes[top_idx]
    tfidf_conf = float(probs[top_idx])

    review_thresh = float(artifacts["eval_summary"]["model_1_query_triage"].get("human_review_threshold", 0.65))
    needs_review = tfidf_conf < review_thresh

    lex_col_to_cat = {
        "kw_funding": "Funding",
        "kw_student_debt": "Student Debt",
        "kw_accommodation": "Accommodation",
        "kw_food_support": "Food Support",
        "kw_academic_access": "Academic Access",
        "kw_campus_services": "Campus Services",
        "kw_communication": "Communication",
    }
    matched_lex = [cat for col, cat in lex_col_to_cat.items() if feats[col] == 1]

    used_fallback = False
    final_cat = tfidf_cat
    if needs_review and matched_lex:
        final_cat = matched_lex[0]
        used_fallback = True

    dept, deputy, src_officer, mgmt_exec, default_ext, sla_days = DEPARTMENT_ROUTING[final_cat]
    ext_agency = default_ext
    low_t = feats["clean_text"].lower()
    if "nsfas" in low_t or "allowance" in low_t or "bursary" in low_t:
        ext_agency = "NSFAS"
    elif "dhet" in low_t:
        ext_agency = "DHET"
    elif "municip" in low_t or "water" in low_t or "electric" in low_t:
        ext_agency = "Municipality"

    expected_by = (datetime.now() + timedelta(days=sla_days)).strftime("%d %b %Y")
    duration_text = f"24h acknowledgement · Full resolution target within {sla_days} working days (by {expected_by})"

    # Intake priority score (0-100) using zero-leakage intake signals + unanswered SLA rule
    is_peak = 1 if month in (2, 3, 9, 10) else 0
    log_stu = float(np.log1p(max(students_affected, 1)))
    score = (
        22.0 * int(is_collective)
        + 12.0 * min(max(previous_reports, 0), 3)
        + 10.0 * min(feats["urgency_tone_hits"], 2)
        + 8.0 * min(log_stu / 6.0, 1.0)
        + 8.0 * feats["external_agency_hint"]
        + 6.0 * is_peak
        + (18.0 if days_open >= 7 else (8.0 if days_open >= 3 else 0.0))
    )
    priority_score = round(min(max(score, 0.0), 100.0), 1)
    priority_label = "Urgent" if priority_score >= 60 else ("High" if priority_score >= 35 else "Standard")

    # Determine escalation stage on the 6-stage ladder
    if is_collective and petition_signatures >= 25:
        stage_num = 3
    elif previous_reports >= 1 or days_open >= 7:
        stage_num = 2
    else:
        stage_num = 1

    return {
        "clean_text": feats["clean_text"],
        "predicted_category": final_cat,
        "tfidf_category": tfidf_cat,
        "tfidf_confidence": round(tfidf_conf, 3),
        "needs_human_review": needs_review,
        "used_lexicon_fallback": used_fallback,
        "external_agency_tag": ext_agency,
        "urgency_tone_hits": feats["urgency_tone_hits"],
        "priority_score": priority_score,
        "priority_label": priority_label,
        "escalation_stage_num": stage_num,
        "escalation_stage_label": ESCALATION_LADDER_STAGES[stage_num],
        "assigned_department": dept,
        "assigned_deputy": deputy,
        "assigned_src_officer": src_officer,
        "assigned_management_executive": mgmt_exec,
        "sla_days": sla_days,
        "expected_response_by": expected_by,
        "response_duration_text": duration_text,
        "calendar_stress_weight": float(cal_map.get(month, 1.0)),
    }


def learn_from_user_feedback(
    artifacts: dict[str, Any],
    ticket_id: str,
    campus_id: str,
    query_text: str,
    confirmed_category: str,
    source_role: str = "Handler Confirmation",
    feedback_weight: float = 35.0,
) -> dict[str, Any]:
    """
    Closed-loop continual learning for Model 1:
    1. Records confirmed/corrected de-identified feedback to Monitoring/confirmed_feedback_corpus.csv.
    2. Re-fits Word TF-IDF + LogisticRegression (C=1.0, balanced) over the deduplicated baseline
       templates (weight=1.0) plus verified user/handler feedback samples (weight=feedback_weight).
    3. Saves updated Models/query_category_pipeline.joblib and updates artifacts['query_pipe'] live.
    """
    lex_rules = artifacts["lex_rules"]
    feats = extract_query_lexicon_features(query_text, lex_rules)
    kw_cols = [
        "kw_funding", "kw_student_debt", "kw_accommodation", "kw_food_support",
        "kw_academic_access", "kw_campus_services", "kw_communication",
        "external_agency_hint", "urgency_tone_hits",
    ]
    monitoring_utils.record_confirmed_training_sample(
        repo_root=REPO_ROOT,
        ticket_id=ticket_id,
        campus_id=campus_id,
        clean_text=feats["clean_text"],
        target_category=confirmed_category,
        kw_features={c: feats[c] for c in kw_cols},
        source_role=source_role,
    )

    sb_path = FE_DIR / "fe_query_triage_sandbox.csv"
    sb_df = pd.read_csv(sb_path, usecols=["clean_text", "target_category"] + kw_cols, low_memory=False)
    base_df = sb_df.drop_duplicates(subset=["clean_text"]).copy()
    base_df["sample_weight"] = 1.0

    fb_df = monitoring_utils.load_confirmed_training_samples(REPO_ROOT)
    fb_df = fb_df[fb_df["clean_text"].astype(str).str.len() > 2].copy()
    fb_df["sample_weight"] = float(feedback_weight)

    train_df = pd.concat(
        [base_df[["clean_text", "target_category"] + kw_cols + ["sample_weight"]],
         fb_df[["clean_text", "target_category"] + kw_cols + ["sample_weight"]]],
        ignore_index=True,
    )

    new_pipe = Pipeline([
        ("features", ColumnTransformer([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=4000, sublinear_tf=True), "clean_text"),
            ("lex", "passthrough", kw_cols),
        ])),
        ("clf", LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)),
    ])
    new_pipe.fit(
        train_df[["clean_text"] + kw_cols],
        train_df["target_category"],
        clf__sample_weight=train_df["sample_weight"].values,
    )

    pipe_path = MODELS_DIR / "query_category_pipeline.joblib"
    joblib.dump(new_pipe, pipe_path)
    artifacts["query_pipe"] = new_pipe

    post_check = classify_query(query_text, artifacts)
    return {
        "feedback_samples_total": int(len(fb_df)),
        "base_templates_total": int(len(base_df)),
        "retrained_prediction": post_check["predicted_category"],
        "retrained_confidence": post_check["tfidf_confidence"],
    }


def compute_campus_scorecard(metrics: dict[str, float], scorecard_cfg: dict[str, Any]) -> dict[str, Any]:
    """
    Compute the Stage 4-5 6-Driver Weighted Risk Scorecard (0-100) and per-driver contributions.
    Exact calibration bounds from 2011-2020 training quantiles in Models/early_warning_scorecard_config.json.
    """
    weights = scorecard_cfg["weights"]
    bounds = scorecard_cfg["training_bounds_2011_2020"]

    total_score = 0.0
    contributions: dict[str, float] = {}
    for feat, w in weights.items():
        lo = bounds[feat]["q05"]
        hi = bounds[feat]["q95"]
        val = float(metrics.get(feat, lo))
        scaled = float(np.clip((val - lo) / max(hi - lo, 1e-9), 0.0, 1.0))
        pts = round(w * scaled * 100.0, 2)
        contributions[feat] = pts
        total_score += pts

    total_score = round(min(max(total_score, 0.0), 100.0), 1)
    if total_score >= 65.0:
        tier = "High"
    elif total_score >= 35.0:
        tier = "Medium"
    else:
        tier = "Low"

    return {
        "score_0_100": total_score,
        "risk_tier": tier,
        "driver_contributions": contributions,
    }


def _seed_illustrative_pilot_tickets(artifacts: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Create realistic illustrative Northern Cape Pilot demo tickets (strictly SPU, NC Urban TVET,
    NC Rural TVET, and UNISA Kimberley Regional Service Centre; exact fe_institution_priors site_ids)
    so the App works out of the box before live pilot submissions arrive.
    """
    today = datetime.now().strftime("%Y-%m-%d")
    seeds = [
        {
            "ticket_id": "SV-2026-0101",
            "campus_id": "CAM_040",
            "institution_name": "Sol Plaatje University",
            "campus_name": "Central Campus",
            "province": "Northern Cape",
            "sector": "University",
            "submission_type": "Collective Petition",
            "petition_signatures": 48,
            "students_affected": 120,
            "previous_reports": 2,
            "days_open": 8,
            "date_reported": (datetime.now() - timedelta(days=8)).strftime("%Y-%m-%d"),
            "status": "Overdue / Escalated",
            "handler_confirmed": False,
            "contested_by_student": False,
            "query_text": "NSFAS meal and book allowances for February have not been disbursed for 120 first-year students after repeated emails.",
            "illustrative_demo": True,
        },
        {
            "ticket_id": "SV-2026-0102",
            "campus_id": "TVET_032",
            "institution_name": "Northern Cape Urban TVET College",
            "campus_name": "Northern Cape Urban TVET College (College-wide)",
            "province": "Northern Cape",
            "sector": "TVET",
            "submission_type": "Collective Petition",
            "petition_signatures": 64,
            "students_affected": 210,
            "previous_reports": 3,
            "days_open": 10,
            "date_reported": (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d"),
            "status": "In Progress (External NSFAS)",
            "handler_confirmed": True,
            "contested_by_student": False,
            "query_text": "Urgent: Report 191 students are excluded from classes because NSFAS transitional allowance payments are still delayed.",
            "illustrative_demo": True,
        },
        {
            "ticket_id": "SV-2026-0103",
            "campus_id": "CAM_049",
            "institution_name": "Sol Plaatje University",
            "campus_name": "South Campus",
            "province": "Northern Cape",
            "sector": "University",
            "submission_type": "Private Query",
            "petition_signatures": 1,
            "students_affected": 1,
            "previous_reports": 0,
            "days_open": 2,
            "date_reported": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"),
            "status": "Assigned to Handler",
            "handler_confirmed": True,
            "contested_by_student": False,
            "query_text": "Requesting residence maintenance repair for broken hot-water geyser and leaking bathroom pipe in Block B.",
            "illustrative_demo": True,
        },
        {
            "ticket_id": "SV-2026-0104",
            "campus_id": "TVET_031",
            "institution_name": "Northern Cape Rural TVET College",
            "campus_name": "Northern Cape Rural TVET College (College-wide)",
            "province": "Northern Cape",
            "sector": "TVET",
            "submission_type": "Private Query",
            "petition_signatures": 1,
            "students_affected": 18,
            "previous_reports": 1,
            "days_open": 5,
            "date_reported": (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d"),
            "status": "Awaiting Academic Registry",
            "handler_confirmed": False,
            "contested_by_student": False,
            "query_text": "Students have not received updated exam timetables and learning materials for NC(V) Level 3.",
            "illustrative_demo": True,
        },
        {
            "ticket_id": "SV-2026-0105",
            "campus_id": "CAM_092",
            "institution_name": "University of South Africa",
            "campus_name": "Kimberley Regional Service Centre",
            "province": "Northern Cape",
            "sector": "University",
            "submission_type": "Private Query",
            "petition_signatures": 1,
            "students_affected": 1,
            "previous_reports": 1,
            "days_open": 4,
            "date_reported": (datetime.now() - timedelta(days=4)).strftime("%Y-%m-%d"),
            "status": "In Review",
            "handler_confirmed": False,
            "contested_by_student": False,
            "query_text": "My student account reconciliation shows historic fee arrears blocking financial clearance for registration.",
            "illustrative_demo": True,
        },
        {
            "ticket_id": "SV-2026-0106",
            "campus_id": "CAM_026",
            "institution_name": "Sol Plaatje University",
            "campus_name": "North Campus",
            "province": "Northern Cape",
            "sector": "University",
            "submission_type": "Collective Petition",
            "petition_signatures": 34,
            "students_affected": 75,
            "previous_reports": 2,
            "days_open": 6,
            "date_reported": (datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d"),
            "status": "Assigned to Handler",
            "handler_confirmed": True,
            "contested_by_student": False,
            "query_text": "Evening study venue Wi-Fi outages and backup power cuts are disrupting exam preparation across North Campus.",
            "illustrative_demo": True,
        },
    ]

    enriched = []
    cur_month = datetime.now().month
    for s in seeds:
        pred = classify_query(
            text=s["query_text"],
            artifacts=artifacts,
            is_collective=(s["submission_type"] == "Collective Petition"),
            students_affected=s["students_affected"],
            previous_reports=s["previous_reports"],
            days_open=s["days_open"],
            month=cur_month,
            petition_signatures=s["petition_signatures"],
        )
        s.update(pred)
        s["last_updated"] = today
        enriched.append(s)
    return enriched


def load_tickets(artifacts: dict[str, Any]) -> pd.DataFrame:
    """
    Load persistent Northern Cape pilot ticket ledger, automatically migrating
    or re-seeding legacy non-Northern-Cape illustrative records if detected.
    """
    if not TICKETS_PATH.exists():
        records = _seed_illustrative_pilot_tickets(artifacts)
        TICKETS_PATH.write_text(json.dumps(records, indent=2), encoding="utf-8")
        return pd.DataFrame(records)

    records = json.loads(TICKETS_PATH.read_text(encoding="utf-8"))
    needs_upgrade = any(
        (r.get("illustrative_demo") and r.get("campus_id") not in NORTHERN_CAPE_PILOT_SITE_IDS)
        or "assigned_src_officer" not in r
        or "expected_response_by" not in r
        for r in records
    )
    if needs_upgrade:
        user_records = [
            r for r in records
            if not r.get("illustrative_demo")
        ]
        fresh_seeds = _seed_illustrative_pilot_tickets(artifacts)
        for ur in user_records:
            pred = classify_query(
                text=ur.get("query_text", ""),
                artifacts=artifacts,
                is_collective=(ur.get("submission_type") == "Collective Petition"),
                students_affected=int(ur.get("students_affected", 1)),
                previous_reports=int(ur.get("previous_reports", 0)),
                days_open=int(ur.get("days_open", 0)),
                month=datetime.now().month,
                petition_signatures=int(ur.get("petition_signatures", 1)),
            )
            for k in ("assigned_src_officer", "assigned_management_executive", "expected_response_by", "response_duration_text"):
                ur.setdefault(k, pred[k])
        records = user_records + fresh_seeds
        TICKETS_PATH.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return pd.DataFrame(records)


def save_tickets(df: pd.DataFrame) -> None:
    """Persist ticket ledger cleanly to JSON."""
    records = df.to_dict(orient="records")
    TICKETS_PATH.write_text(json.dumps(records, indent=2), encoding="utf-8")


def _persist_reviews_dual(df: pd.DataFrame) -> None:
    """Persist all recorded platform reviews to both JSON and structured CSV datasets."""
    REVIEWS_PATH.write_text(json.dumps(df.to_dict(orient="records"), indent=2), encoding="utf-8")
    df.to_csv(REVIEWS_CSV_PATH, index=False, encoding="utf-8")


def load_reviews() -> pd.DataFrame:
    """Load recorded Platform Usability & Transparency reviews (JSON + CSV dataset)."""
    if not REVIEWS_PATH.exists():
        now_utc = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        today = datetime.now().strftime("%Y-%m-%d")
        starter = [
            {
                "review_id": "REV-001",
                "reviewer_role": "SPU Undergraduate Student (Kimberley)",
                "institution_name": "Sol Plaatje University",
                "rating": 5,
                "ease_of_use": "Clear & Easy",
                "comment": "Having an instant ticket number, SLA date, and seeing both the SRC officer and Bursaries Deputy removes the guesswork after submitting.",
                "date_submitted": today,
                "submitted_timestamp_utc": now_utc,
                "email_recipient": REVIEW_RECIPIENT_EMAIL,
                "email_dispatch_status": "Baseline Seed",
                "illustrative_demo": True,
            },
            {
                "review_id": "REV-002",
                "reviewer_role": "SRC Welfare Representative (NC Urban TVET)",
                "institution_name": "Northern Cape Urban TVET College",
                "rating": 5,
                "ease_of_use": "Clear & Easy",
                "comment": "Separation between external NSFAS delays and campus maintenance helps the SRC escalate to the right decision-maker early.",
                "date_submitted": today,
                "submitted_timestamp_utc": now_utc,
                "email_recipient": REVIEW_RECIPIENT_EMAIL,
                "email_dispatch_status": "Baseline Seed",
                "illustrative_demo": True,
            },
            {
                "review_id": "REV-003",
                "reviewer_role": "Campus Support Officer (NC Rural TVET)",
                "institution_name": "Northern Cape Rural TVET College",
                "rating": 4,
                "ease_of_use": "Clear & Easy",
                "comment": "The 7-day overdue alert and plain-language category check make weekly student-affairs triage much faster across rural campuses.",
                "date_submitted": today,
                "submitted_timestamp_utc": now_utc,
                "email_recipient": REVIEW_RECIPIENT_EMAIL,
                "email_dispatch_status": "Baseline Seed",
                "illustrative_demo": True,
            },
        ]
        df = pd.DataFrame(starter)
        _persist_reviews_dual(df)
        return df

    df = pd.DataFrame(json.loads(REVIEWS_PATH.read_text(encoding="utf-8")))
    if not REVIEWS_CSV_PATH.exists():
        _persist_reviews_dual(df)
    return df


def build_review_mailto_url(review_row: dict[str, Any]) -> str:
    """Create a pre-filled mailto link targeting siyajndzobs@gmail.com as instant client fallback."""
    subj = f"[Student Voice] New {review_row['rating']}★ Review ({review_row['review_id']}) — {review_row['institution_name']}"
    body = (
        f"Student Voice Platform Review Recorded\n"
        f"Review ID: {review_row['review_id']}\n"
        f"Institution: {review_row['institution_name']}\n"
        f"Reviewer Role: {review_row['reviewer_role']}\n"
        f"Rating: {review_row['rating']} / 5\n"
        f"Usability: {review_row['ease_of_use']}\n"
        f"Timestamp (UTC): {review_row['submitted_timestamp_utc']}\n\n"
        f"Comment:\n{review_row['comment']}\n"
    )
    return f"mailto:{REVIEW_RECIPIENT_EMAIL}?subject={quote(subj)}&body={quote(body)}"


def send_review_email_notification(
    review_row: dict[str, Any],
    smtp_password: str | None = None,
    smtp_sender: str | None = None,
) -> tuple[bool, str]:
    """
    Immediately dispatch review notification email to siyajndzobs@gmail.com via Gmail SSL SMTP
    when SMTP_PASSWORD (Gmail App Password) is configured in environment or Streamlit Secrets.
    """
    pw = str(smtp_password or os.environ.get("SMTP_PASSWORD") or "").strip()
    sender = str(smtp_sender or os.environ.get("SMTP_SENDER") or REVIEW_RECIPIENT_EMAIL).strip()
    if not pw:
        return False, "SMTP_PASSWORD not configured yet; saved to dataset & ready via one-click mailto."

    msg = EmailMessage()
    msg["Subject"] = f"[Student Voice] {review_row['rating']}★ Review ({review_row['review_id']}) — {review_row['institution_name']}"
    msg["From"] = sender
    msg["To"] = REVIEW_RECIPIENT_EMAIL
    msg.set_content(
        f"A new Student Voice platform review was recorded:\n\n"
        f"Review ID: {review_row['review_id']}\n"
        f"Institution: {review_row['institution_name']}\n"
        f"Reviewer Role: {review_row['reviewer_role']}\n"
        f"Rating: {review_row['rating']} / 5\n"
        f"Cognitive Usability: {review_row['ease_of_use']}\n"
        f"Submitted (UTC): {review_row['submitted_timestamp_utc']}\n\n"
        f"Feedback:\n{review_row['comment']}\n"
    )
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
            server.login(sender, pw)
            server.send_message(msg)
        return True, f"Sent immediately to {REVIEW_RECIPIENT_EMAIL}"
    except Exception as exc:
        return False, f"Saved to dataset (SMTP send failed: {exc})"


def save_review(
    reviewer_role: str,
    institution_name: str,
    rating: int,
    ease_of_use: str,
    comment: str,
    smtp_password: str | None = None,
    smtp_sender: str | None = None,
) -> tuple[pd.DataFrame, dict[str, Any], bool, str, str]:
    """Record a platform review to JSON + CSV datasets and immediately attempt email dispatch."""
    df = load_reviews()
    now_utc = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    new_row = {
        "review_id": f"REV-{len(df) + 1:03d}",
        "reviewer_role": reviewer_role.strip() or "Northern Cape Pilot User",
        "institution_name": institution_name,
        "rating": int(rating),
        "ease_of_use": ease_of_use,
        "comment": comment.strip(),
        "date_submitted": datetime.now().strftime("%Y-%m-%d"),
        "submitted_timestamp_utc": now_utc,
        "email_recipient": REVIEW_RECIPIENT_EMAIL,
        "email_dispatch_status": "Pending",
        "illustrative_demo": False,
    }
    sent_ok, dispatch_msg = send_review_email_notification(new_row, smtp_password=smtp_password, smtp_sender=smtp_sender)
    new_row["email_dispatch_status"] = "Sent" if sent_ok else "Queued (Awaiting SMTP Secret)"
    updated = pd.concat([pd.DataFrame([new_row]), df], ignore_index=True)
    _persist_reviews_dual(updated)
    mailto_url = build_review_mailto_url(new_row)
    return updated, new_row, sent_ok, dispatch_msg, mailto_url


def build_campus_scorecard_table(
    artifacts: dict[str, Any],
    tickets_df: pd.DataFrame,
    selected_month: int,
    operational_overrides: dict[str, dict[str, float]] | None = None,
) -> pd.DataFrame:
    """
    Compute live Early-Warning Scorecard (0-100) for all 170 verified sites,
    combining institutional priors, calendar stress, and live open ticket pressure.
    """
    priors = artifacts["inst_priors"].copy()
    cal_df = artifacts["cal_weights"]
    cal_weight = float(cal_df.loc[cal_df["month"] == selected_month, "calendar_stress_weight"].iloc[0])
    scorecard_cfg = artifacts["scorecard_cfg"]
    bounds = scorecard_cfg["training_bounds_2011_2020"]

    open_tickets = tickets_df[tickets_df["status"] != "Resolved"].copy() if len(tickets_df) else tickets_df
    t_grp = (
        open_tickets.groupby("campus_id")
        .agg(
            open_tickets=("ticket_id", "count"),
            overdue_tickets=("days_open", lambda s: int((s >= 7).sum())),
            nsfas_tickets=("external_agency_tag", lambda s: int((s == "NSFAS").sum())),
            max_stage=("escalation_stage_num", "max"),
        )
        .reset_index()
        if len(open_tickets) > 0
        else pd.DataFrame(columns=["campus_id", "open_tickets", "overdue_tickets", "nsfas_tickets", "max_stage"])
    )

    merged = priors.merge(t_grp, left_on="site_id", right_on="campus_id", how="left")
    for col in ["open_tickets", "overdue_tickets", "nsfas_tickets", "max_stage"]:
        merged[col] = merged[col].fillna(0).astype(int)

    # Neutral calibrated baseline rates from 2011-2020 medians so campuses without live feeds start cleanly
    base_delay = (bounds["funding_delay_rate"]["q05"] + bounds["funding_delay_rate"]["q95"]) * 0.25
    base_excl = (bounds["financial_exclusion_rate"]["q05"] + bounds["financial_exclusion_rate"]["q95"]) * 0.20
    base_comp = (bounds["service_complaint_rate"]["q05"] + bounds["service_complaint_rate"]["q95"]) * 0.20

    rows = []
    for _, r in merged.iterrows():
        sid = r["site_id"]
        enr = float(r["enrolment_2014"]) if pd.notna(r["enrolment_2014"]) and r["enrolment_2014"] > 0 else 5000.0
        # Live open tickets scale campus grievances per 1,000 students & boost funding/service pressure
        live_griev_per_1k = (r["open_tickets"] / max(enr, 500.0)) * 1000.0 * 4.0
        delay_rate = base_delay + 0.025 * r["nsfas_tickets"] + 0.015 * r["overdue_tickets"]
        excl_rate = base_excl + 0.008 * r["overdue_tickets"]
        comp_rate = base_comp + 0.004 * r["open_tickets"]
        prior_prot = 1.0 if r["max_stage"] >= 3 else 0.0

        # Apply any interactive scenario overrides (e.g., Northern Cape simulation slider in Management tab)
        if operational_overrides and sid in operational_overrides:
            ov = operational_overrides[sid]
            delay_rate = ov.get("funding_delay_rate", delay_rate)
            excl_rate = ov.get("financial_exclusion_rate", excl_rate)
            comp_rate = ov.get("service_complaint_rate", comp_rate)
            live_griev_per_1k = ov.get("grievances_per_1k_students", live_griev_per_1k)
            prior_prot = ov.get("prior_protests_3m", prior_prot)

        sc = compute_campus_scorecard(
            {
                "funding_delay_rate": delay_rate,
                "financial_exclusion_rate": excl_rate,
                "service_complaint_rate": comp_rate,
                "grievances_per_1k_students": live_griev_per_1k,
                "prior_protests_3m": prior_prot,
                "target_calendar_stress_weight": cal_weight,
            },
            scorecard_cfg,
        )
        rows.append({
            "site_id": sid,
            "institution_name": r["institution_name"],
            "campus_or_site_name": r["campus_or_site_name"],
            "sector": r["sector"],
            "province": r["province"],
            "enrolment_2014": r["enrolment_2014"],
            "hist_vulnerability_tier": r["hist_vulnerability_tier"],
            "is_unreported_or_zero_caution": bool(r["is_unreported_or_zero_caution"]),
            "open_tickets": int(r["open_tickets"]),
            "overdue_tickets": int(r["overdue_tickets"]),
            "nsfas_tickets": int(r["nsfas_tickets"]),
            "score_0_100": sc["score_0_100"],
            "risk_tier": sc["risk_tier"],
            "driver_contributions": sc["driver_contributions"],
        })

    out = pd.DataFrame(rows).sort_values(["score_0_100", "open_tickets"], ascending=[False, False]).reset_index(drop=True)
    return out


def get_learn_hub_data() -> dict[str, pd.DataFrame]:
    """Load verified empirical evidence from Data/Merged/ for the Education Learn Hub."""
    return {
        "ladder": pd.read_csv(MERGED_DIR / "escalation_ladder_reference_and_mapping_2000_2026.csv"),
        "damage_registry": pd.read_csv(MERGED_DIR / "Reported_Damage_Estimates_Registry.csv"),
        "fmf_consequences": pd.read_csv(MERGED_DIR / "FMF_Financial_Policy_Consequences_2015_2017.csv"),
        "vandalism_2020_21": pd.read_csv(MERGED_DIR / "University_Vandalism_Repair_Costs.csv"),
        "sanews_2016": pd.read_csv(MERGED_DIR / "SANews_Institutional_Damage_Evidence.csv"),
    }


def get_sasria_hub_view(artifacts: dict[str, Any]) -> dict[str, Any]:
    """
    Core Sasria Resilience Hub data loader (Institution-Only Privacy Firewall).
    Intentionally receives ZERO ticket or student grievance inputs.
    """
    ev_hist = pd.read_csv(MERGED_DIR / "SASRIA_Event_Loss_History.csv")
    loss_ratios = pd.read_csv(MERGED_DIR / "SASRIA_Annual_Loss_Ratios.csv")
    he_claims = pd.read_csv(MERGED_DIR / "SASRIA_Higher_Education_Claims.csv")
    src_info = pd.read_csv(MERGED_DIR / "SASRIA_Source_Information.csv")

    # Also summarize institutional insurance coverage benchmarks from fe_early_warning_campus_month.csv (aggregate only)
    ew_path = FE_DIR / "fe_early_warning_campus_month.csv"
    cov_summary = pd.DataFrame()
    if ew_path.exists():
        ew_cov = pd.read_csv(ew_path, usecols=["university_type", "insured_coverage_ratio", "support_to_security_ratio"])
        cov_summary = (
            ew_cov.groupby("university_type", as_index=False)
            .agg(
                median_insured_coverage_ratio=("insured_coverage_ratio", "median"),
                min_insured_coverage_ratio=("insured_coverage_ratio", "min"),
                median_support_to_security=("support_to_security_ratio", "median"),
            )
        )

    return {
        "event_loss_history": ev_hist,
        "annual_loss_ratios": loss_ratios,
        "higher_education_claims": he_claims,
        "source_info": src_info,
        "coverage_benchmarks": cov_summary,
        "institution_directory": artifacts["inst_priors"][
            ["site_id", "institution_name", "campus_or_site_name", "sector", "province", "hist_damage_per_student_zar", "is_unreported_or_zero_caution"]
        ].copy(),
    }
