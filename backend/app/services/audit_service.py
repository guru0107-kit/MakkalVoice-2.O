"""Audit logging and Fraud & Fairness synthetic demonstration checks."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.models.models import AuditLog

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
SYNTH_DIR = ROOT_DIR / "datasets" / "synthetic"


def record_audit_log(
    db: Session,
    *,
    actor_id: int | None,
    actor_email: str | None,
    actor_role: str,
    action: str,
    target_type: str,
    target_id: str,
    details: str,
) -> None:
    entry = AuditLog(
        actor_id=actor_id,
        actor_email=actor_email,
        actor_role=actor_role,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details,
    )
    db.add(entry)


def compute_fairness_and_fraud_audit(db_complaints: list[Any]) -> dict[str, Any]:
    """
    Simple explainable audit review flags using synthetic worker_activity.csv & ward_statistics.csv
    combined with live SQLite complaint metrics.
    Important: Produces review flags only, never automatic accusations or punishments.
    """
    worker_flags: list[dict[str, Any]] = []
    ward_flags: list[dict[str, Any]] = []
    worker_activity_rows: list[dict[str, Any]] = []
    ward_stats_rows: list[dict[str, Any]] = []

    worker_csv = SYNTH_DIR / "worker_activity.csv"
    if worker_csv.exists():
        with open(worker_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                closed = int(row["complaints_closed"])
                avg_mins = int(row["avg_closure_minutes"])
                photo_rate = float(row["photo_evidence_rate"])
                rec = {
                    "worker_id": row["worker_id"],
                    "worker_name": row["worker_name"],
                    "department": row["department"],
                    "ward": row["ward"],
                    "day_index": int(row["day_index"]),
                    "complaints_closed": closed,
                    "avg_closure_minutes": avg_mins,
                    "photo_evidence_rate": photo_rate,
                }
                worker_activity_rows.append(rec)
                if closed >= 15 or (avg_mins < 15 and closed >= 8):
                    worker_flags.append({
                        "severity": "Review Flag",
                        "worker_id": row["worker_id"],
                        "worker_name": row["worker_name"],
                        "department": row["department"],
                        "day_index": int(row["day_index"]),
                        "metric": f"{closed} closures in {avg_mins}m avg (photo rate {int(photo_rate*100)}%)",
                        "explanation": "Unusual bulk closure spike detected in synthetic demonstration log. Requires supervisor spot-check, not proof of wrongdoing.",
                    })

    ward_csv = SYNTH_DIR / "ward_statistics.csv"
    if ward_csv.exists():
        with open(ward_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                ward_stats_rows.append({
                    "ward": row["ward"],
                    "area": row["area"],
                    "total_complaints": int(row["total_complaints"]),
                    "resolved_complaints": int(row["resolved_complaints"]),
                    "resolution_rate_pct": float(row["resolution_rate_pct"]),
                    "avg_resolution_hours": float(row["avg_resolution_hours"]),
                })
        if ward_stats_rows:
            avg_hours_all = sum(w["avg_resolution_hours"] for w in ward_stats_rows) / len(ward_stats_rows)
            for w in ward_stats_rows:
                if w["avg_resolution_hours"] > avg_hours_all * 1.55 or w["resolution_rate_pct"] < 60.0:
                    ward_flags.append({
                        "severity": "Equity Review Flag",
                        "ward": w["ward"],
                        "avg_resolution_hours": w["avg_resolution_hours"],
                        "baseline_avg_hours": round(avg_hours_all, 1),
                        "resolution_rate_pct": w["resolution_rate_pct"],
                        "explanation": f"Ward resolution time ({w['avg_resolution_hours']}h) is substantially slower than citywide synthetic average ({avg_hours_all:.1f}h). Check staffing or resource allocation.",
                    })

    # Live DB check for same-day bulk closures
    resolved_by_worker: dict[int, int] = {}
    for c in db_complaints:
        if c.status == "Resolved" and c.assigned_worker_id:
            resolved_by_worker[c.assigned_worker_id] = resolved_by_worker.get(c.assigned_worker_id, 0) + 1

    return {
        "disclaimer": "All flags below are advisory review indicators based on synthetic demonstration audit data and live queue activity. They are not proof of misconduct and do not trigger automatic penalties.",
        "worker_review_flags": worker_flags,
        "ward_disparity_flags": ward_flags,
        "ward_statistics": ward_stats_rows,
        "live_worker_resolved_counts": resolved_by_worker,
    }
