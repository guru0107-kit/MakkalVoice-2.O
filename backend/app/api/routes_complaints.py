"""Citizen complaint submission, AI preview analysis, tracking, and clarification routes."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.auth.security import get_current_user, require_roles
from app.database.db import get_db
from app.ml.engine import WARDS_METADATA, ComplaintValidationError, ai_engine
from app.models.models import Complaint, ComplaintHistory, User
from app.schemas.schemas import ClarificationRequest, ComplaintAnalyzeRequest
from app.services.audit_service import record_audit_log
from app.services.complaint_serializer import serialize_complaint

router = APIRouter(prefix="/api", tags=["Complaints & Citizen Portal"])

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = BACKEND_DIR / "uploads"

DEPARTMENTS = [
    "Water Supply",
    "Roads and Infrastructure",
    "Electricity",
    "Sanitation",
    "Public Health",
    "Police and Public Safety",
]


def _save_upload(upload: UploadFile | None, prefix: str) -> str | None:
    if upload is None or not upload.filename:
        return None
    ext = Path(upload.filename).suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
        raise HTTPException(
            status_code=422,
            detail="Unsupported image format. Please upload PNG, JPG, JPEG, WEBP, or GIF.",
        )
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    fname = f"{prefix}_{uuid.uuid4().hex[:12]}{ext}"
    dest = UPLOAD_DIR / fname
    content = upload.file.read()
    if len(content) > 8 * 1024 * 1024:
        raise HTTPException(status_code=422, detail="Image size must be under 8 MB.")
    dest.write_bytes(content)
    return f"/uploads/{fname}"


@router.get("/meta/wards")
def get_wards_and_departments() -> dict[str, Any]:
    return {"wards": WARDS_METADATA, "departments": DEPARTMENTS}


@router.post("/complaints/analyze")
def analyze_complaint_preview(
    payload: ComplaintAnalyzeRequest,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        integrity_flag, integrity_note = ai_engine.validate_and_check_integrity(
            payload.title, payload.description
        )
    except ComplaintValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    lang = ai_engine.detect_language(f"{payload.title} {payload.description}")
    dept_res = ai_engine.predict_department(payload.title, payload.description)
    urg_res = ai_engine.predict_urgency(
        payload.title, payload.description, dept_res["predicted_department"]
    )
    existing = db.query(Complaint).all()
    group_code, is_primary, sim, matched_code = ai_engine.detect_duplicate_group(
        payload.title, payload.description, payload.ward, existing, "INC-PREVIEW"
    )
    affected = 1 + (
        sum(1 for c in existing if c.duplicate_group_id == group_code) if not is_primary else 0
    )
    cost, score, breakdown = ai_engine.calculate_budget_priority(
        dept_res["predicted_department"],
        urg_res["predicted_urgency"],
        affected,
        0,
        bool(dept_res["secondary_department"]),
    )
    return {
        "language_detected": lang,
        "integrity_flag": integrity_flag,
        "integrity_note": integrity_note,
        **dept_res,
        **urg_res,
        "possible_duplicate": not is_primary,
        "matched_complaint_code": matched_code,
        "duplicate_similarity": sim,
        "estimated_repair_cost": cost,
        "priority_score": score,
        "priority_breakdown": breakdown,
    }


@router.post("/complaints", status_code=status.HTTP_201_CREATED)
def submit_complaint(
    title: str = Form(...),
    description: str = Form(...),
    ward: str = Form(...),
    street: str = Form(""),
    latitude: float | None = Form(None),
    longitude: float | None = Form(None),
    image: UploadFile | None = File(None),
    current_user: User = Depends(require_roles("citizen")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        integrity_flag, integrity_note = ai_engine.validate_and_check_integrity(title, description)
    except ComplaintValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    image_url = _save_upload(image, "citizen")

    ward_meta = next((w for w in WARDS_METADATA if w["ward"] == ward), WARDS_METADATA[0])
    area = ward_meta["area"]
    lat = latitude if latitude is not None else ward_meta["lat"]
    lng = longitude if longitude is not None else ward_meta["lng"]

    lang = ai_engine.detect_language(f"{title} {description}")
    dept_res = ai_engine.predict_department(title, description)
    urg_res = ai_engine.predict_urgency(title, description, dept_res["predicted_department"])

    existing = db.query(Complaint).all()
    next_num = len(existing) + 1
    complaint_code = f"MV-2026-{next_num:04d}"
    next_group_code = f"INC-2026-{next_num:04d}"

    group_code, is_primary, sim, matched_code = ai_engine.detect_duplicate_group(
        title, description, ward, existing, next_group_code
    )
    same_group_items = [c for c in existing if c.duplicate_group_id == group_code]
    affected_count = len(same_group_items) + 1

    cost, score, breakdown = ai_engine.calculate_budget_priority(
        dept_res["predicted_department"],
        urg_res["predicted_urgency"],
        affected_count,
        0,
        bool(dept_res["secondary_department"]),
    )

    comp = Complaint(
        complaint_code=complaint_code,
        citizen_id=current_user.id,
        title=title.strip(),
        description=description.strip(),
        ward=ward_meta["ward"],
        area=area,
        street=street.strip(),
        latitude=lat,
        longitude=lng,
        image_url=image_url,
        language_detected=lang,
        integrity_flag=integrity_flag,
        integrity_note=integrity_note,
        predicted_department=dept_res["predicted_department"],
        department_confidence=dept_res["department_confidence"],
        secondary_department=dept_res["secondary_department"],
        bounce_risk=dept_res["bounce_risk"],
        bounce_risk_reason=dept_res["bounce_risk_reason"],
        final_department=dept_res["predicted_department"],
        predicted_urgency=urg_res["predicted_urgency"],
        urgency_confidence=urg_res["urgency_confidence"],
        urgency_reason=urg_res["urgency_reason"],
        urgency_highlights_json=json.dumps(urg_res["urgency_highlights"], ensure_ascii=False),
        final_urgency=urg_res["predicted_urgency"],
        duplicate_group_id=group_code,
        is_primary_in_group=is_primary,
        duplicate_similarity=sim,
        estimated_repair_cost=cost,
        priority_score=score,
        priority_breakdown_json=json.dumps(breakdown),
        status="Pending",
    )
    db.add(comp)
    db.flush()

    # Recompute priority scores of siblings in the same duplicate group (never deleting any!)
    for sib in same_group_items:
        days_open = max(0, (datetime.now(timezone.utc) - sib.created_at.replace(tzinfo=timezone.utc)).days)
        _, sib_score, sib_bd = ai_engine.calculate_budget_priority(
            sib.final_department,
            sib.final_urgency,
            affected_count,
            days_open,
            bool(sib.secondary_department),
            sib.estimated_repair_cost,
        )
        sib.priority_score = sib_score
        sib.priority_breakdown_json = json.dumps(sib_bd)

    dup_note = (
        f" Linked to existing incident group {group_code} (similar to {matched_code}, score {sim})."
        if not is_primary
        else f" Created new incident group {group_code}."
    )
    sec_note = f" Supporting dept: {comp.secondary_department}." if comp.secondary_department else ""
    db.add(
        ComplaintHistory(
            complaint_id=comp.id,
            actor_id=current_user.id,
            actor_role="citizen",
            action="Complaint Submitted",
            details=f"AI classified as {comp.predicted_department} ({comp.final_urgency} urgency).{sec_note}{dup_note}",
        )
    )
    record_audit_log(
        db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        actor_role="citizen",
        action="COMPLAINT_CREATED",
        target_type="complaint",
        target_id=comp.complaint_code,
        details=f"Submitted in {comp.ward}; AI Dept={comp.predicted_department}, Urgency={comp.predicted_urgency}, Group={comp.duplicate_group_id}",
    )
    db.commit()
    db.refresh(comp)
    return serialize_complaint(comp, db)


@router.get("/complaints/my")
def get_my_complaints(
    current_user: User = Depends(require_roles("citizen")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = (
        db.query(Complaint)
        .filter(Complaint.citizen_id == current_user.id)
        .order_by(Complaint.created_at.desc())
        .all()
    )
    return [serialize_complaint(c, db) for c in rows]


@router.get("/complaints/{complaint_id}")
def get_complaint_detail(
    complaint_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found.")

    if current_user.role == "citizen" and comp.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Citizens can only view their own complaints.")
    if current_user.role == "worker" and comp.assigned_worker_id != current_user.id:
        raise HTTPException(status_code=403, detail="Workers can only view complaints assigned to them.")

    data = serialize_complaint(comp, db)
    related = (
        db.query(Complaint)
        .filter(Complaint.duplicate_group_id == comp.duplicate_group_id, Complaint.id != comp.id)
        .order_by(Complaint.created_at.asc())
        .all()
    )
    data["related_complaints"] = [
        {
            "id": r.id,
            "complaint_code": r.complaint_code,
            "title": r.title,
            "ward": r.ward,
            "status": r.status,
            "is_primary_in_group": r.is_primary_in_group,
            "created_at": r.created_at,
        }
        for r in related
    ]
    return data


@router.post("/complaints/{complaint_id}/clarify")
def add_citizen_clarification(
    complaint_id: int,
    payload: ClarificationRequest,
    current_user: User = Depends(require_roles("citizen")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    if comp.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only clarify your own complaints.")

    comp.clarification_text = payload.clarification_text.strip()
    if comp.integrity_flag == "needs_clarification":
        comp.integrity_flag = "none"
        comp.integrity_note = "Citizen provided additional clarification details."
    elif comp.integrity_flag == "review_irrelevant":
        comp.integrity_note = "Citizen submitted clarification; awaiting admin review."

    # Re-run AI dept/urgency with enriched context while preserving any admin overrides
    combined_desc = f"{comp.description} Clarification: {comp.clarification_text}"
    dept_res = ai_engine.predict_department(comp.title, combined_desc)
    urg_res = ai_engine.predict_urgency(comp.title, combined_desc, dept_res["predicted_department"])
    comp.predicted_department = dept_res["predicted_department"]
    comp.department_confidence = dept_res["department_confidence"]
    comp.secondary_department = dept_res["secondary_department"]
    if not comp.admin_override_reason:
        comp.final_department = dept_res["predicted_department"]
        comp.final_urgency = urg_res["predicted_urgency"]
    comp.predicted_urgency = urg_res["predicted_urgency"]
    comp.urgency_confidence = urg_res["urgency_confidence"]
    comp.urgency_reason = urg_res["urgency_reason"]
    comp.urgency_highlights_json = json.dumps(urg_res["urgency_highlights"], ensure_ascii=False)

    db.add(
        ComplaintHistory(
            complaint_id=comp.id,
            actor_id=current_user.id,
            actor_role="citizen",
            action="Clarification Added",
            details=comp.clarification_text,
        )
    )
    db.commit()
    db.refresh(comp)
    return serialize_complaint(comp, db)
