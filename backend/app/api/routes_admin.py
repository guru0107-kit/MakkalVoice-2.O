"""Administrator Portal routes: dashboard analytics, assignments, AI overrides, budget, audit."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth.security import require_roles
from app.database.db import get_db
from app.ml.engine import ai_engine
from app.models.models import AuditLog, Complaint, ComplaintHistory, User
from app.schemas.schemas import AdminAssignRequest, AdminOverrideRequest
from app.services.audit_service import compute_fairness_and_fraud_audit, record_audit_log
from app.services.complaint_serializer import serialize_complaint

router = APIRouter(prefix="/api/admin", tags=["Administrator Portal"])

METRICS_PATH = Path(__file__).resolve().parent.parent / "ml" / "artifacts" / "metrics.json"


@router.get("/dashboard")
def get_admin_dashboard(
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    complaints = db.query(Complaint).order_by(Complaint.priority_score.desc()).all()
    workers = db.query(User).filter(User.role == "worker").order_by(User.name.asc()).all()

    total = len(complaints)
    pending = sum(1 for c in complaints if c.status == "Pending")
    in_progress = sum(1 for c in complaints if c.status == "In Progress")
    resolved = sum(1 for c in complaints if c.status == "Resolved")
    high_priority = sum(1 for c in complaints if c.final_urgency in ("High", "Emergency"))
    flagged_integrity = sum(1 for c in complaints if c.integrity_flag != "none")
    bounce_risk_count = sum(1 for c in complaints if c.bounce_risk)

    # Department stats
    dept_map: dict[str, dict[str, Any]] = {}
    for c in complaints:
        d = c.final_department
        entry = dept_map.setdefault(
            d, {"department": d, "total": 0, "pending": 0, "in_progress": 0, "resolved": 0, "est_budget": 0}
        )
        entry["total"] += 1
        if c.status == "Pending":
            entry["pending"] += 1
        elif c.status == "In Progress":
            entry["in_progress"] += 1
        else:
            entry["resolved"] += 1
        entry["est_budget"] += c.estimated_repair_cost

    # Ward stats
    ward_map: dict[str, dict[str, Any]] = {}
    for c in complaints:
        w = c.ward
        entry = ward_map.setdefault(
            w, {"ward": w, "area": c.area, "total": 0, "resolved": 0, "high_emergency": 0}
        )
        entry["total"] += 1
        if c.status == "Resolved":
            entry["resolved"] += 1
        if c.final_urgency in ("High", "Emergency"):
            entry["high_emergency"] += 1

    # Duplicate groups (preserves original and all related complaints)
    groups_map: dict[str, list[Complaint]] = {}
    for c in complaints:
        groups_map.setdefault(c.duplicate_group_id, []).append(c)

    duplicate_groups = []
    for gid, members in groups_map.items():
        members_sorted = sorted(members, key=lambda x: x.created_at)
        primary = members_sorted[0]
        duplicate_groups.append({
            "duplicate_group_id": gid,
            "affected_reports": len(members_sorted),
            "department": primary.final_department,
            "urgency": primary.final_urgency,
            "ward": primary.ward,
            "original_complaint": {
                "id": primary.id,
                "complaint_code": primary.complaint_code,
                "title": primary.title,
                "status": primary.status,
                "created_at": primary.created_at,
            },
            "related_complaints": [
                {
                    "id": m.id,
                    "complaint_code": m.complaint_code,
                    "title": m.title,
                    "status": m.status,
                    "similarity": m.duplicate_similarity,
                    "created_at": m.created_at,
                }
                for m in members_sorted[1:]
            ],
        })
    duplicate_groups.sort(key=lambda g: g["affected_reports"], reverse=True)

    # Budget priority recommendations (top ranked)
    budget_recommendations = [
        {
            "id": c.id,
            "complaint_code": c.complaint_code,
            "title": c.title,
            "ward": c.ward,
            "final_department": c.final_department,
            "secondary_department": c.secondary_department,
            "final_urgency": c.final_urgency,
            "status": c.status,
            "priority_score": c.priority_score,
            "estimated_repair_cost": c.estimated_repair_cost,
            "priority_breakdown": json.loads(c.priority_breakdown_json or "{}"),
            "admin_override_reason": c.admin_override_reason,
        }
        for c in complaints
    ]

    fairness_audit = compute_fairness_and_fraud_audit(complaints)
    recent_logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(25).all()

    return {
        "summary": {
            "total_complaints": total,
            "pending_complaints": pending,
            "in_progress_complaints": in_progress,
            "resolved_complaints": resolved,
            "high_priority_complaints": high_priority,
            "flagged_integrity_complaints": flagged_integrity,
            "bounce_risk_complaints": bounce_risk_count,
            "duplicate_incident_groups": len(duplicate_groups),
        },
        "department_stats": list(dept_map.values()),
        "ward_stats": list(ward_map.values()),
        "duplicate_groups": duplicate_groups,
        "budget_recommendations": budget_recommendations,
        "fairness_audit": fairness_audit,
        "workers": [
            {
                "id": w.id,
                "name": w.name,
                "email": w.email,
                "department": w.department,
                "ward": w.ward,
                "assigned_count": sum(1 for c in complaints if c.assigned_worker_id == w.id and c.status != "Resolved"),
            }
            for w in workers
        ],
        "complaints": [serialize_complaint(c, db) for c in complaints],
        "audit_logs": [
            {
                "id": log.id,
                "actor_email": log.actor_email,
                "actor_role": log.actor_role,
                "action": log.action,
                "target_type": log.target_type,
                "target_id": log.target_id,
                "details": log.details,
                "created_at": log.created_at,
            }
            for log in recent_logs
        ],
    }


@router.get("/complaints")
def list_all_complaints(
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = db.query(Complaint).order_by(Complaint.priority_score.desc()).all()
    return [serialize_complaint(c, db) for c in rows]


@router.get("/model-metrics")
def get_model_metrics(
    current_user: User = Depends(require_roles("admin")),
) -> dict[str, Any]:
    if not METRICS_PATH.exists():
        return {
            "status": "not_trained",
            "note": "Model metrics file not yet generated. Run backend/app/ml/train.py to evaluate on held-out test split.",
        }
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


@router.post("/complaints/{complaint_id}/assign")
def assign_complaint_to_worker(
    complaint_id: int,
    payload: AdminAssignRequest,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found.")

    worker = db.query(User).filter(User.id == payload.worker_id, User.role == "worker").first()
    if not worker:
        raise HTTPException(status_code=404, detail="Selected government worker not found.")

    comp.assigned_worker_id = worker.id
    comp.admin_instructions = (payload.admin_instructions or "").strip() or None
    if comp.status == "Pending":
        comp.status = "In Progress"

    details = f"Assigned to {worker.name} ({worker.department})."
    if comp.admin_instructions:
        details += f" Instructions: {comp.admin_instructions}"

    db.add(
        ComplaintHistory(
            complaint_id=comp.id,
            actor_id=current_user.id,
            actor_role="admin",
            action="Assigned to Worker",
            details=details,
        )
    )
    record_audit_log(
        db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        actor_role="admin",
        action="ADMIN_ASSIGN_WORKER",
        target_type="complaint",
        target_id=comp.complaint_code,
        details=details,
    )
    db.commit()
    db.refresh(comp)
    return serialize_complaint(comp, db)


@router.post("/complaints/{complaint_id}/override")
def override_or_approve_ai(
    complaint_id: int,
    payload: AdminOverrideRequest,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found.")

    changes = []
    if payload.final_department and payload.final_department != comp.final_department:
        changes.append(f"Department: {comp.final_department} -> {payload.final_department}")
        comp.final_department = payload.final_department

    if payload.final_urgency and payload.final_urgency != comp.final_urgency:
        changes.append(f"Urgency: {comp.final_urgency} -> {payload.final_urgency}")
        comp.final_urgency = payload.final_urgency

    if payload.mark_integrity_clear and comp.integrity_flag != "none":
        changes.append(f"Integrity flag cleared ({comp.integrity_flag} -> none)")
        comp.integrity_flag = "none"
        comp.integrity_note = "Reviewed and cleared by Administrator."

    comp.admin_override_reason = payload.override_reason.strip()

    # Recalculate budget priority score after human override
    group_count = db.query(Complaint).filter(Complaint.duplicate_group_id == comp.duplicate_group_id).count()
    days_open = max(0, (datetime.now(timezone.utc) - comp.created_at.replace(tzinfo=timezone.utc)).days)
    cost, score, breakdown = ai_engine.calculate_budget_priority(
        comp.final_department,
        comp.final_urgency,
        group_count,
        days_open,
        bool(comp.secondary_department),
    )
    comp.estimated_repair_cost = cost
    comp.priority_score = score
    comp.priority_breakdown_json = json.dumps(breakdown)

    summary_text = "; ".join(changes) if changes else "AI recommendation reviewed and approved"
    detail_msg = f"{summary_text}. Written reason: {comp.admin_override_reason}"

    db.add(
        ComplaintHistory(
            complaint_id=comp.id,
            actor_id=current_user.id,
            actor_role="admin",
            action="Admin AI Review / Override",
            details=detail_msg,
        )
    )
    record_audit_log(
        db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        actor_role="admin",
        action="ADMIN_AI_OVERRIDE",
        target_type="complaint",
        target_id=comp.complaint_code,
        details=detail_msg,
    )
    db.commit()
    db.refresh(comp)
    return serialize_complaint(comp, db)


@router.get("/audit-logs")
def get_audit_logs(
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    return [
        {
            "id": log.id,
            "actor_email": log.actor_email,
            "actor_role": log.actor_role,
            "action": log.action,
            "target_type": log.target_type,
            "target_id": log.target_id,
            "details": log.details,
            "created_at": log.created_at,
        }
        for log in logs
    ]
