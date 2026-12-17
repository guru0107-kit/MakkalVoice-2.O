"""Pydantic request and response schemas for Makkal Voice 2.0."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=160)
    password: str = Field(..., min_length=6, max_length=128)
    ward: str | None = Field(default="Ward 1 - Adyar North", max_length=100)


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=4, max_length=160)
    password: str = Field(..., min_length=4, max_length=128)


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str
    department: str | None = None
    ward: str | None = None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ComplaintAnalyzeRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=220)
    description: str = Field(..., min_length=1, max_length=4000)
    ward: str = Field(default="Ward 1 - Adyar North")


class ClarificationRequest(BaseModel):
    clarification_text: str = Field(..., min_length=5, max_length=2000)


class WorkerUpdateRequest(BaseModel):
    status: Literal["Pending", "In Progress", "Resolved"]
    worker_notes: str | None = Field(default=None, max_length=2000)


class AdminAssignRequest(BaseModel):
    worker_id: int
    admin_instructions: str | None = Field(default=None, max_length=1500)


class AdminOverrideRequest(BaseModel):
    final_department: str | None = None
    final_urgency: Literal["Low", "Medium", "High", "Emergency"] | None = None
    override_reason: str = Field(..., min_length=5, max_length=1000)
    mark_integrity_clear: bool = False


class HistoryItemOut(BaseModel):
    id: int
    actor_role: str
    action: str
    details: str
    created_at: datetime


class ComplaintOut(BaseModel):
    id: int
    complaint_code: str
    citizen_id: int
    citizen_name: str | None = None
    title: str
    description: str
    ward: str
    area: str
    street: str | None = ""
    latitude: float
    longitude: float
    image_url: str | None = None
    completion_image_url: str | None = None

    language_detected: str
    integrity_flag: str
    integrity_note: str | None = None
    clarification_text: str | None = None

    predicted_department: str
    department_confidence: float
    secondary_department: str | None = None
    bounce_risk: bool
    bounce_risk_reason: str | None = None
    final_department: str

    predicted_urgency: str
    urgency_confidence: float
    urgency_reason: str
    urgency_highlights: list[dict[str, Any]] = []
    final_urgency: str

    duplicate_group_id: str
    is_primary_in_group: bool
    duplicate_similarity: float
    affected_reports_count: int = 1

    estimated_repair_cost: int
    priority_score: float
    priority_breakdown: dict[str, Any] = {}

    status: str
    assigned_worker_id: int | None = None
    assigned_worker_name: str | None = None
    admin_instructions: str | None = None
    admin_override_reason: str | None = None
    worker_notes: str | None = None

    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None = None
    history: list[HistoryItemOut] = []
