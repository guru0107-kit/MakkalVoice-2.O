"""Seed initial demo accounts and representative civic complaints into SQLite."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.auth.security import hash_password
from app.ml.engine import WARDS_METADATA, ai_engine
from app.models.models import Complaint, ComplaintHistory, User

SEED_COMPLAINTS = [
    {
        "title": "Sewage water mixing with drinking tap supply in Mylapore",
        "description": "Residents on Temple Tank Road in Mylapore get foul smelling muddy tap water since yesterday morning. Severe waterborne illness risk for children.",
        "ward": "Ward 3 - Mylapore East",
        "area": "Mylapore",
        "street": "Temple Tank Road",
        "status": "In Progress",
        "days_ago": 2,
        "worker_email": "worker.water@makkalvoice.gov",
        "admin_instructions": "Isolate branch valve immediately and test water samples with Public Health team.",
    },
    {
        "title": "Live snapped overhead wire sparking near Anna Nagar bus stop",
        "description": "An overhead power cable snapped onto the wet road near Anna Nagar West bus stop. It is sparking continuously and commuters cannot pass safely.",
        "ward": "Ward 2 - Anna Nagar West",
        "area": "Anna Nagar",
        "street": "Kamaraj Salai",
        "status": "Pending",
        "days_ago": 1,
        "worker_email": None,
        "admin_instructions": None,
    },
    {
        "title": "Huge potholes causing two-wheeler skids on Velachery main road",
        "description": "Multiple deep potholes near Velachery South junction have caused three bike skids this week. Stagnant rainwater hides the crater depth.",
        "ward": "Ward 5 - Velachery South",
        "area": "Velachery",
        "street": "Lake View Street",
        "status": "In Progress",
        "days_ago": 5,
        "worker_email": "worker.roads@makkalvoice.gov",
        "admin_instructions": "Fill cold-mix asphalt temporary patch today and schedule full resurfacing.",
    },
    {
        "title": "Kuppai thotti overflow aagi smell thaangala T Nagar market",
        "description": "T Nagar Market corner la garbage bin 5 days ah clear pannala. Full naatham and kosu thollai romba adhigam.",
        "ward": "Ward 6 - T. Nagar Market",
        "area": "T. Nagar",
        "street": "Market Avenue",
        "status": "Pending",
        "days_ago": 4,
        "worker_email": None,
        "admin_instructions": None,
    },
    {
        "title": "குடிநீர் குழாய் உடைந்து சாலை சேதமடைந்துள்ளது அடையாறு",
        "description": "அடையாறு காந்தி மெயின் ரோட்டில் குடிநீர் குழாய் உடைந்து தண்ணீர் வீணாகிறது. சாலை முழுவதும் குழியாக மாறி வருகிறது.",
        "ward": "Ward 1 - Adyar North",
        "area": "Adyar",
        "street": "Gandhi Main Road",
        "status": "Resolved",
        "days_ago": 7,
        "worker_email": "worker.water@makkalvoice.gov",
        "admin_instructions": "Replace 6-inch HDPE joint and coordinate road patch.",
        "worker_notes": "Replaced damaged HDPE pipe joint, restored water pressure, and coordinated temporary road compaction.",
    },
    {
        "title": "Stagnant rainwater breeding dengue mosquitoes near Royapuram school",
        "description": "Four children near Royapuram Harbour school lane tested positive for dengue fever due to stagnant drain water.",
        "ward": "Ward 7 - Royapuram Harbour",
        "area": "Royapuram",
        "street": "School Lane",
        "status": "Pending",
        "days_ago": 3,
        "worker_email": None,
        "admin_instructions": None,
    },
    {
        "title": "Traffic signal dead at Guindy Industrial crossroad",
        "description": "Main 4-way traffic signal at Guindy Industrial junction is non-functional causing near-collisions during peak hours.",
        "ward": "Ward 8 - Guindy Industrial",
        "area": "Guindy",
        "street": "Station Approach Road",
        "status": "Pending",
        "days_ago": 2,
        "worker_email": None,
        "admin_instructions": None,
    },
]


def seed_database(db: Session) -> None:
    if db.query(User).count() > 0:
        return

    demo_users = [
        User(
            name="Ananya Krishnan (Citizen)",
            email="citizen@makkalvoice.in",
            password_hash=hash_password("Citizen@123"),
            role="citizen",
            ward="Ward 1 - Adyar North",
        ),
        User(
            name="Ravi Shankar (Citizen)",
            email="ravi@makkalvoice.in",
            password_hash=hash_password("Citizen@123"),
            role="citizen",
            ward="Ward 2 - Anna Nagar West",
        ),
        User(
            name="Arun Kumar (Water Supply)",
            email="worker.water@makkalvoice.gov",
            password_hash=hash_password("Worker@123"),
            role="worker",
            department="Water Supply",
            ward="Ward 1 - Adyar North",
        ),
        User(
            name="Priya Sundaram (Roads)",
            email="worker.roads@makkalvoice.gov",
            password_hash=hash_password("Worker@123"),
            role="worker",
            department="Roads and Infrastructure",
            ward="Ward 5 - Velachery South",
        ),
        User(
            name="Karthik Raja (Electricity)",
            email="worker.electric@makkalvoice.gov",
            password_hash=hash_password("Worker@123"),
            role="worker",
            department="Electricity",
            ward="Ward 2 - Anna Nagar West",
        ),
        User(
            name="Meena Devi (Sanitation)",
            email="worker.sanitation@makkalvoice.gov",
            password_hash=hash_password("Worker@123"),
            role="worker",
            department="Sanitation",
            ward="Ward 6 - T. Nagar Market",
        ),
        User(
            name="Suresh Babu (Public Health)",
            email="worker.health@makkalvoice.gov",
            password_hash=hash_password("Worker@123"),
            role="worker",
            department="Public Health",
            ward="Ward 7 - Royapuram Harbour",
        ),
        User(
            name="Lakshmi Narayanan (Safety)",
            email="worker.safety@makkalvoice.gov",
            password_hash=hash_password("Worker@123"),
            role="worker",
            department="Police and Public Safety",
            ward="Ward 8 - Guindy Industrial",
        ),
        User(
            name="Dr. V. Raghavan (Commissioner Admin)",
            email="admin@makkalvoice.gov",
            password_hash=hash_password("Admin@123"),
            role="admin",
            department="Municipal Administration",
            ward="All Wards",
        ),
    ]
    db.add_all(demo_users)
    db.commit()

    users_by_email = {u.email: u for u in db.query(User).all()}
    citizen = users_by_email["citizen@makkalvoice.in"]
    ward_lookup = {w["ward"]: w for w in WARDS_METADATA}

    existing_list: list[Complaint] = []
    for idx, item in enumerate(SEED_COMPLAINTS, start=1):
        w_meta = ward_lookup.get(item["ward"], WARDS_METADATA[0])
        lang = ai_engine.detect_language(f"{item['title']} {item['description']}")
        dept_res = ai_engine.predict_department(item["title"], item["description"])
        urg_res = ai_engine.predict_urgency(item["title"], item["description"], dept_res["predicted_department"])

        group_code, is_primary, sim, _ = ai_engine.detect_duplicate_group(
            item["title"], item["description"], item["ward"], existing_list, f"INC-2026-{idx:04d}"
        )
        group_count = 1 + sum(1 for c in existing_list if c.duplicate_group_id == group_code)
        cost, score, breakdown = ai_engine.calculate_budget_priority(
            dept_res["predicted_department"],
            urg_res["predicted_urgency"],
            group_count,
            item["days_ago"],
            bool(dept_res["secondary_department"]),
        )

        worker = users_by_email.get(item["worker_email"]) if item["worker_email"] else None
        created_dt = datetime.now(timezone.utc) - timedelta(days=item["days_ago"])
        resolved_dt = (created_dt + timedelta(days=2)) if item["status"] == "Resolved" else None

        comp = Complaint(
            complaint_code=f"MV-2026-{idx:04d}",
            citizen_id=citizen.id,
            title=item["title"],
            description=item["description"],
            ward=item["ward"],
            area=item["area"],
            street=item["street"],
            latitude=w_meta["lat"] + (idx * 0.0012 - 0.004),
            longitude=w_meta["lng"] + (idx * 0.0011 - 0.004),
            language_detected=lang,
            integrity_flag="none",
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
            status=item["status"],
            assigned_worker_id=worker.id if worker else None,
            admin_instructions=item.get("admin_instructions"),
            worker_notes=item.get("worker_notes"),
            created_at=created_dt,
            updated_at=resolved_dt or created_dt,
            resolved_at=resolved_dt,
        )
        db.add(comp)
        db.flush()
        db.add(
            ComplaintHistory(
                complaint_id=comp.id,
                actor_id=citizen.id,
                actor_role="citizen",
                action="Complaint Submitted",
                details=f"AI routed to {comp.predicted_department} ({comp.predicted_urgency} urgency).",
                created_at=created_dt,
            )
        )
        if worker:
            db.add(
                ComplaintHistory(
                    complaint_id=comp.id,
                    actor_id=users_by_email["admin@makkalvoice.gov"].id,
                    actor_role="admin",
                    action="Assigned to Worker",
                    details=f"Assigned to {worker.name}. Instructions: {item.get('admin_instructions') or 'Standard protocol'}",
                    created_at=created_dt + timedelta(hours=3),
                )
            )
        if item["status"] == "Resolved":
            db.add(
                ComplaintHistory(
                    complaint_id=comp.id,
                    actor_id=worker.id if worker else None,
                    actor_role="worker",
                    action="Marked Resolved",
                    details=item.get("worker_notes") or "Issue resolved.",
                    created_at=resolved_dt,
                )
            )
        existing_list.append(comp)

    db.commit()
