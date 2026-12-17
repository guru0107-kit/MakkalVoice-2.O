"""Helper functions to serialize Complaint ORM rows with computed group counts and JSON fields."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy.orm import Session

from app.models.models import Complaint


def serialize_complaint(comp: Complaint, db: Session) -> dict[str, Any]:
    group_count = (
        db.query(Complaint)
        .filter(Complaint.duplicate_group_id == comp.duplicate_group_id)
        .count()
    )
    try:
        highlights = json.loads(comp.urgency_highlights_json or "[]")
    except Exception:
        highlights = []
    try:
        breakdown = json.loads(comp.priority_breakdown_json or "{}")
    except Exception:
        breakdown = {}

    history_items = [
        {
            "id": h.id,
            "actor_role": h.actor_role,
            "action": h.action,
            "details": h.details,
            "created_at": h.created_at,
        }
        for h in sorted(comp.history, key=lambda x: x.created_at)
    ]

    return {
        "id": comp.id,
        "complaint_code": comp.complaint_code,
        "citizen_id": comp.citizen_id,
        "citizen_name": comp.citizen.name if comp.citizen else None,
        "title": comp.title,
        "description": comp.description,
        "ward": comp.ward,
        "area": comp.area,
        "street": comp.street or "",
        "latitude": comp.latitude,
        "longitude": comp.longitude,
        "image_url": comp.image_url,
        "completion_image_url": comp.completion_image_url,
        "language_detected": comp.language_detected,
        "integrity_flag": comp.integrity_flag,
        "integrity_note": comp.integrity_note,
        "clarification_text": comp.clarification_text,
        "predicted_department": comp.predicted_department,
        "department_confidence": comp.department_confidence,
        "secondary_department": comp.secondary_department,
        "bounce_risk": comp.bounce_risk,
        "bounce_risk_reason": comp.bounce_risk_reason,
        "final_department": comp.final_department,
        "predicted_urgency": comp.predicted_urgency,
        "urgency_confidence": comp.urgency_confidence,
        "urgency_reason": comp.urgency_reason,
        "urgency_highlights": highlights,
        "final_urgency": comp.final_urgency,
        "duplicate_group_id": comp.duplicate_group_id,
        "is_primary_in_group": comp.is_primary_in_group,
        "duplicate_similarity": comp.duplicate_similarity,
        "affected_reports_count": group_count,
        "estimated_repair_cost": comp.estimated_repair_cost,
        "priority_score": comp.priority_score,
        "priority_breakdown": breakdown,
        "status": comp.status,
        "assigned_worker_id": comp.assigned_worker_id,
        "assigned_worker_name": comp.assigned_worker.name if comp.assigned_worker else None,
        "admin_instructions": comp.admin_instructions,
        "admin_override_reason": comp.admin_override_reason,
        "worker_notes": comp.worker_notes,
        "created_at": comp.created_at,
        "updated_at": comp.updated_at,
        "resolved_at": comp.resolved_at,
        "history": history_items,
    }
