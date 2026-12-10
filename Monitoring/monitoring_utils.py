"""
Monitoring and audit logging utilities for Student-Voice.
Tracks handler category/priority corrections, query triage confidence drift,
and campus early-warning tier distributions without storing personal identifiers.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import pandas as pd


def get_monitoring_dir(repo_root: Path) -> Path:
    """Return the Monitoring directory path, ensuring it exists."""
    mon_dir = repo_root / "Monitoring"
    mon_dir.mkdir(parents=True, exist_ok=True)
    return mon_dir


def log_handler_correction(
    repo_root: Path,
    ticket_id: str,
    campus_id: str,
    predicted_category: str,
    corrected_category: str,
    predicted_confidence: float,
    handler_role: str,
    notes: str = "",
) -> Path:
    """Append a de-identified handler correction entry for scheduled retraining review."""
    mon_dir = get_monitoring_dir(repo_root)
    log_path = mon_dir / "handler_corrections_log.csv"
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ticket_id": ticket_id,
        "campus_id": campus_id,
        "predicted_category": predicted_category,
        "corrected_category": corrected_category,
        "predicted_confidence": round(float(predicted_confidence), 4),
        "category_changed": bool(predicted_category != corrected_category),
        "handler_role": handler_role,
        "notes": notes.strip(),
    }
    df_new = pd.DataFrame([entry])
    if log_path.exists():
        df_old = pd.read_csv(log_path)
        df_all = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df_all = df_new
    df_all.to_csv(log_path, index=False)
    return log_path


def load_handler_corrections(repo_root: Path) -> pd.DataFrame:
    """Load recorded handler corrections or return an empty schema-aligned DataFrame."""
    log_path = get_monitoring_dir(repo_root) / "handler_corrections_log.csv"
    cols = [
        "timestamp_utc", "ticket_id", "campus_id", "predicted_category",
        "corrected_category", "predicted_confidence", "category_changed",
        "handler_role", "notes",
    ]
    if not log_path.exists():
        return pd.DataFrame(columns=cols)
    return pd.read_csv(log_path)


def record_confirmed_training_sample(
    repo_root: Path,
    ticket_id: str,
    campus_id: str,
    clean_text: str,
    target_category: str,
    kw_features: dict,
    source_role: str = "Handler Confirmation",
) -> Path:
    """Persist a verified, de-identified (text, category, lexicon) training sample for continual Model 1 learning."""
    mon_dir = get_monitoring_dir(repo_root)
    fb_path = mon_dir / "confirmed_feedback_corpus.csv"
    row = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ticket_id": str(ticket_id),
        "campus_id": str(campus_id),
        "clean_text": str(clean_text).strip(),
        "target_category": str(target_category).strip(),
        "source_role": str(source_role),
    }
    for k, v in kw_features.items():
        if k != "clean_text":
            row[k] = int(v)

    df_new = pd.DataFrame([row])
    if fb_path.exists():
        df_old = pd.read_csv(fb_path)
        df_old = df_old[df_old["ticket_id"].astype(str) != str(ticket_id)]
        df_all = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df_all = df_new
    df_all.to_csv(fb_path, index=False)
    return fb_path


def load_confirmed_training_samples(repo_root: Path) -> pd.DataFrame:
    """Load all confirmed continual-learning feedback samples."""
    fb_path = get_monitoring_dir(repo_root) / "confirmed_feedback_corpus.csv"
    if not fb_path.exists():
        return pd.DataFrame()
    return pd.read_csv(fb_path)


def snapshot_drift_audit(
    repo_root: Path,
    tickets_df: pd.DataFrame,
    scorecard_df: pd.DataFrame,
    review_threshold: float = 0.65,
) -> dict:
    """Record a summary snapshot of triage low-confidence share and alert tier mix."""
    mon_dir = get_monitoring_dir(repo_root)
    audit_path = mon_dir / "drift_audit_log.json"

    low_conf_rate = (
        float((tickets_df["tfidf_confidence"] < review_threshold).mean())
        if len(tickets_df) > 0 and "tfidf_confidence" in tickets_df.columns
        else 0.0
    )
    tier_counts = (
        scorecard_df["risk_tier"].value_counts().to_dict()
        if len(scorecard_df) > 0 and "risk_tier" in scorecard_df.columns
        else {}
    )
    snapshot = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_active_tickets": int(len(tickets_df)),
        "low_confidence_review_rate": round(low_conf_rate, 4),
        "contested_tickets": int(tickets_df.get("contested_by_student", pd.Series(dtype=bool)).sum()) if len(tickets_df) else 0,
        "campus_tier_distribution": tier_counts,
    }
    history = []
    if audit_path.exists():
        try:
            history = json.loads(audit_path.read_text(encoding="utf-8"))
        except Exception:
            history = []
    history.append(snapshot)
    audit_path.write_text(json.dumps(history[-50:], indent=2), encoding="utf-8")
    return snapshot
