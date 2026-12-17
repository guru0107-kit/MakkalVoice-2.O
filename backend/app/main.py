"""FastAPI application entrypoint for Makkal Voice 2.0."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes_admin import router as admin_router
from app.api.routes_auth import router as auth_router
from app.api.routes_complaints import router as complaints_router
from app.api.routes_worker import router as worker_router
from app.database.db import Base, SessionLocal, engine
from app.database.seed import seed_database
from app.ml.engine import ai_engine

BACKEND_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BACKEND_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ai_engine.load_models()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Makkal Voice 2.0 API",
    description="AI-Powered Citizen Grievance Triage, Prioritization & Resolution Engine (HackNorth Polar Edition - Track 1.3)",
    version="2.0.0",
    lifespan=lifespan,
)

cors_raw = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
)
allow_origins = [o.strip() for o in cors_raw.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

app.include_router(auth_router)
app.include_router(complaints_router)
app.include_router(worker_router)
app.include_router(admin_router)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "Makkal Voice 2.0 API", "team": "WHO CARES"}
