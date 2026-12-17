"""End-to-end pytest suite covering auth, RBAC, AI triage, duplicate grouping, and demo workflow."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Use an isolated test SQLite DB so dev DB is untouched
TEST_DB = Path(__file__).resolve().parent / "test_makkal_voice.db"
if TEST_DB.exists():
    TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"

from app.database.db import engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
    engine.dispose()
    if TEST_DB.exists():
        TEST_DB.unlink()


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_health(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_validation_rejects_empty_and_gibberish(client: TestClient):
    login_r = client.post(
        "/api/auth/login",
        json={"email": "citizen@makkalvoice.in", "password": "Citizen@123"},
    )
    assert login_r.status_code == 200
    token = login_r.json()["access_token"]

    bad = client.post(
        "/api/complaints",
        headers=auth_header(token),
        data={"title": "aa", "description": "aaaaaaaaaa", "ward": "Ward 1 - Adyar North"},
    )
    assert bad.status_code == 422


def test_full_end_to_end_demo_workflow(client: TestClient):
    # 1. Citizen logs in
    cit_login = client.post(
        "/api/auth/login",
        json={"email": "citizen@makkalvoice.in", "password": "Citizen@123"},
    )
    assert cit_login.status_code == 200
    cit_token = cit_login.json()["access_token"]

    # 2. Citizen submits water leak damaging a road (Tanglish + English mix with typo)
    sub_r = client.post(
        "/api/complaints",
        headers=auth_header(cit_token),
        data={
            "title": "Water pipe leak damaging road near Gandhi Main Road",
            "description": "Drinking water pipe leekage near Gandhi Main Road in Adyar is flooding and breaking the asphalt road surface.",
            "ward": "Ward 1 - Adyar North",
            "street": "Gandhi Main Road",
        },
    )
    assert sub_r.status_code == 201, sub_r.text
    comp = sub_r.json()
    comp_id = comp["id"]
    assert comp["predicted_department"] == "Water Supply"
    assert comp["secondary_department"] == "Roads and Infrastructure"
    assert comp["predicted_urgency"] in {"High", "Emergency"}
    assert len(comp["urgency_highlights"]) >= 1
    assert 0 < comp["priority_score"] <= 100

    # 3. Duplicate submission preserves BOTH reports under shared duplicate_group_id
    dup_r = client.post(
        "/api/complaints",
        headers=auth_header(cit_token),
        data={
            "title": "Gandhi Main Road water pipe udainju road damage aaguthu",
            "description": "Adyar Gandhi Main Road drinking water pipe leak flooding the asphalt road.",
            "ward": "Ward 1 - Adyar North",
            "street": "Gandhi Main Road",
        },
    )
    assert dup_r.status_code == 201
    dup_comp = dup_r.json()
    assert dup_comp["duplicate_group_id"] == comp["duplicate_group_id"]
    assert dup_comp["affected_reports_count"] >= 2

    # 4. Admin logs in, reviews dashboard, overrides/approves with reason, and assigns worker
    adm_login = client.post(
        "/api/auth/login",
        json={"email": "admin@makkalvoice.gov", "password": "Admin@123"},
    )
    assert adm_login.status_code == 200
    adm_token = adm_login.json()["access_token"]

    dash = client.get("/api/admin/dashboard", headers=auth_header(adm_token))
    assert dash.status_code == 200
    dash_data = dash.json()
    water_worker = next(w for w in dash_data["workers"] if w["department"] == "Water Supply")

    # Citizen cannot access admin dashboard
    forbidden_cit = client.get("/api/admin/dashboard", headers=auth_header(cit_token))
    assert forbidden_cit.status_code == 403

    ov = client.post(
        f"/api/admin/complaints/{comp_id}/override",
        headers=auth_header(adm_token),
        json={
            "final_department": "Water Supply",
            "final_urgency": "High",
            "override_reason": "Confirmed water main damage to road; coordinate with Roads team.",
        },
    )
    assert ov.status_code == 200

    assign_r = client.post(
        f"/api/admin/complaints/{comp_id}/assign",
        headers=auth_header(adm_token),
        json={
            "worker_id": water_worker["id"],
            "admin_instructions": "Shut valve, repair pipe leak, notify Roads crew.",
        },
    )
    assert assign_r.status_code == 200
    assert assign_r.json()["status"] == "In Progress"

    # 5. Another worker (Roads) CANNOT update a complaint not assigned to them
    roads_login = client.post(
        "/api/auth/login",
        json={"email": "worker.roads@makkalvoice.gov", "password": "Worker@123"},
    )
    roads_token = roads_login.json()["access_token"]
    unauth_worker = client.patch(
        f"/api/worker/complaints/{comp_id}",
        headers=auth_header(roads_token),
        data={"status": "Resolved", "worker_notes": "Should fail"},
    )
    assert unauth_worker.status_code == 403

    # 6. Assigned Water worker updates status to Resolved
    w_login = client.post(
        "/api/auth/login",
        json={"email": "worker.water@makkalvoice.gov", "password": "Worker@123"},
    )
    w_token = w_login.json()["access_token"]
    upd = client.patch(
        f"/api/worker/complaints/{comp_id}",
        headers=auth_header(w_token),
        data={"status": "Resolved", "worker_notes": "Replaced leaking clamp and tested supply."},
    )
    assert upd.status_code == 200
    assert upd.json()["status"] == "Resolved"

    # 7. Citizen sees the updated Resolved status and worker notes
    cit_check = client.get(f"/api/complaints/{comp_id}", headers=auth_header(cit_token))
    assert cit_check.status_code == 200
    assert cit_check.json()["status"] == "Resolved"
    assert "Replaced leaking clamp" in cit_check.json()["worker_notes"]
