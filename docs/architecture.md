# Makkal Voice 2.0 — System Architecture

## Overview
Makkal Voice 2.0 is a three-portal citizen grievance management platform built for **HackNorth Polar Edition (Track 1.3)** by **Team WHO CARES**.

```
[ React + Vite + Tailwind Frontend ]
   ├── Landing Page (TN CM Helpline 1100 external link)
   ├── Citizen Portal (Submit, Voice/Image, AI Triage Preview, Track, Clarify)
   ├── Worker Portal (Assigned-only Queue, Status Updates, Completion Photo)
   └── Admin Portal (KPIs, Recharts, Leaflet Map, Assign, Override, Budget, Audit)
            │
            ▼  REST API + JWT Bearer Auth
[ FastAPI Backend + RBAC + Audit Logs ]
   ├── Auth & Security (bcrypt password hashing, JWT role checks)
   ├── AI Triage Engine (Scikit-learn TF-IDF + LogisticRegression)
   │     ├── Validation & Integrity (non-punitive clarification flags)
   │     ├── Multilingual Detection (en, ta, ta-en, hi, hi-en, te)
   │     ├── 6-Dept Classification + Secondary Dept + Bounce-Risk Flag
   │     ├── Explainable Urgency + Word-Level Highlight Extraction
   │     ├── Duplicate Clustering (Zero-Deletion Group Linking)
   │     └── Explainable Budget Priority Engine (0-100 Score)
   └── SQLite Database (users, complaints, complaint_history, audit_logs)
```

## Security & Governance Principles
1. **Strict RBAC**: Citizens access only their own complaints; Workers access only complaints assigned to them; Administrators manage assignments, overrides, and analytics.
2. **Human-in-the-Loop**: AI recommendations never automatically decide government spending or accuse workers; overrides require a written reason stored in `audit_logs`.
3. **Zero-Deletion Duplicate Handling**: Similar complaints share a `duplicate_group_id` while every citizen's individual record and report count remain preserved.
4. **Fairness & Integrity**: No citizen reputation score; typos, mixed-language writing, and missing photos never reduce complaint priority.
