"""Government Worker Portal routes: strictly scoped to complaints assigned to current worker."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.routes_complaints import _save_upload
from app.auth.security import require_roles
from app.database.db import get_db
from app.models.models import Complaint, ComplaintHistory, User
from app.services.audit_service import record_audit_log
from app.services.complaint_serializer import serialize_complaint

router = APIRouter(prefix="/api/worker", tags=["Government Worker Portal"])


@router.get("/complaints")
def list_assigned_complaints(
    current_user: User = Depends(require_roles("worker")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = (
        db.query(Complaint)
        .filter(Complaint.assigned_worker_id == current_user.id)
        .order_by(Complaint.priority_score.desc(), Complaint.created_at.desc())
        .all()
    )
    return [serialize_complaint(c, db) for c in rows]


@router.patch("/complaints/{complaint_id}")
def update_assigned_complaint(
    complaint_id: int,
    status_value: str = Form(..., alias="status"),
    worker_notes: str = Form(""),
    completion_image: UploadFile | None = File(None),
    current_user: User = Depends(require_roles("worker")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if status_value not in {"Pending", "In Progress", "Resolved"}:
        raise HTTPException(status_code=422, detail="Status must be Pending, In Progress, or Resolved.")

    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    if comp.assigned_worker_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Access denied: workers can only update complaints assigned to them.",
        )

    old_status = comp.status
    comp.status = status_value
    if worker_notes.strip():
        comp.worker_notes = worker_notes.strip()

    photo_url = _save_upload(completion_image, "completion")
    if photo_url:
        comp.completion_image_url = photo_url

    if status_value == "Resolved" and not comp.resolved_at:
        comp.resolved_at = datetime.now(timezone.utc)
    elif status_value != "Resolved":
        comp.resolved_at = None

    note_detail = f"Status changed from {old_status} to {status_value}."
    if worker_notes.strip():
        note_detail += f" Notes: {worker_notes.strip()}"
    if photo_url:
        note_detail += " Completion evidence photo uploaded."

    db.add(
        ComplaintHistory(
            complaint_id=comp.id,
            actor_id=current_user.id,
            actor_role="worker",
            action=f"Worker Updated ({status_value})",
            details=note_detail,
        )
    )
    record_audit_log(
        db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        actor_role="worker",
        action="WORKER_STATUS_UPDATE",
        target_type="complaint",
        target_id=comp.complaint_code,
        details=note_detail,
    )
    db.commit()
    db.refresh(comp)
    return serialize_complaint(comp, db)
