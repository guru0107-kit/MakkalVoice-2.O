"""SQLAlchemy ORM models for Makkal Voice 2.0."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database.db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(160), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(24), nullable=False, default="citizen")  # citizen | worker | admin
    department = Column(String(80), nullable=True)
    ward = Column(String(80), nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    submitted_complaints = relationship(
        "Complaint", back_populates="citizen", foreign_keys="Complaint.citizen_id"
    )
    assigned_complaints = relationship(
        "Complaint", back_populates="assigned_worker", foreign_keys="Complaint.assigned_worker_id"
    )


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    complaint_code = Column(String(32), unique=True, index=True, nullable=False)
    citizen_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    title = Column(String(220), nullable=False)
    description = Column(Text, nullable=False)
    ward = Column(String(100), nullable=False, index=True)
    area = Column(String(100), nullable=False)
    street = Column(String(140), nullable=True, default="")
    latitude = Column(Float, nullable=False, default=13.0418)
    longitude = Column(Float, nullable=False, default=80.2341)

    image_url = Column(String(300), nullable=True)
    completion_image_url = Column(String(300), nullable=True)

    # Language & Integrity
    language_detected = Column(String(24), nullable=False, default="en")
    integrity_flag = Column(String(40), nullable=False, default="none")  # none | needs_clarification | review_irrelevant
    integrity_note = Column(Text, nullable=True)
    clarification_text = Column(Text, nullable=True)

    # AI Department & Multi-department responsibility
    predicted_department = Column(String(80), nullable=False)
    department_confidence = Column(Float, nullable=False, default=0.0)
    secondary_department = Column(String(80), nullable=True)
    bounce_risk = Column(Boolean, nullable=False, default=False)
    bounce_risk_reason = Column(Text, nullable=True)
    final_department = Column(String(80), nullable=False)

    # Explainable Urgency
    predicted_urgency = Column(String(24), nullable=False)
    urgency_confidence = Column(Float, nullable=False, default=0.0)
    urgency_reason = Column(Text, nullable=False)
    urgency_highlights_json = Column(Text, nullable=False, default="[]")
    final_urgency = Column(String(24), nullable=False)

    # Duplicate Grouping (preserves every individual complaint!)
    duplicate_group_id = Column(String(40), nullable=False, index=True)
    is_primary_in_group = Column(Boolean, nullable=False, default=True)
    duplicate_similarity = Column(Float, nullable=False, default=1.0)

    # Budget Engine (synthetic demonstration estimates)
    estimated_repair_cost = Column(Integer, nullable=False, default=15000)
    priority_score = Column(Float, nullable=False, default=50.0)
    priority_breakdown_json = Column(Text, nullable=False, default="{}")

    # Workflow & Resolution
    status = Column(String(24), nullable=False, default="Pending", index=True)  # Pending | In Progress | Resolved
    assigned_worker_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    admin_instructions = Column(Text, nullable=True)
    admin_override_reason = Column(Text, nullable=True)
    worker_notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)
    resolved_at = Column(DateTime, nullable=True)

    citizen = relationship("User", back_populates="submitted_complaints", foreign_keys=[citizen_id])
    assigned_worker = relationship("User", back_populates="assigned_complaints", foreign_keys=[assigned_worker_id])
    history = relationship("ComplaintHistory", back_populates="complaint", cascade="all, delete-orphan")


class ComplaintHistory(Base):
    __tablename__ = "complaint_history"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False, index=True)
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    actor_role = Column(String(24), nullable=False, default="system")
    action = Column(String(80), nullable=False)
    details = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    complaint = relationship("Complaint", back_populates="history")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor_id = Column(Integer, nullable=True)
    actor_email = Column(String(160), nullable=True)
    actor_role = Column(String(24), nullable=False, default="system")
    action = Column(String(100), nullable=False)
    target_type = Column(String(60), nullable=False)
    target_id = Column(String(60), nullable=False)
    details = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)
