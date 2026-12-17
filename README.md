# Makkal Voice 2.0

**Tagline:** Every Voice Matters. Every Problem Deserves Action.  
**Team:** WHO CARES  
**Hackathon:** HackNorth Polar Edition — Track 1.3 (Petition Triage Engine for Citizen Grievances)

Makkal Voice 2.0 is a full-stack, AI-powered citizen grievance management platform that connects **Citizens**, **Government Field Workers**, and **Municipal Administrators**. It converts multilingual citizen complaints into explainable, prioritized, and accountable civic tasks.

---

## Technology Stack

- **Frontend:** React 18, Vite, Tailwind CSS, Recharts, Leaflet (OpenStreetMap), Lucide Icons
- **Backend:** Python FastAPI, SQLAlchemy ORM, Pydantic, `bcrypt` password hashing, `PyJWT` role-based auth
- **Database:** SQLite (`backend/makkal_voice.db`)
- **AI / ML:** Python, Scikit-learn (`TfidfVectorizer` word + char-wb n-grams, `LogisticRegression`, cosine similarity)
- **Testing:** `pytest` + FastAPI `TestClient`

---

## Core Portals & Features

1. **Citizen Portal (`/citizen`)**
   - Register and log in securely.
   - Submit complaints by ward/street with optional photo upload and browser speech-to-text voice input.
   - Strict input validation rejecting empty/gibberish submissions with helpful guidance; suspicious/off-topic submissions are flagged for human review without penalizing spelling typos, mixed-language writing, or missing photos.
   - Real-time AI triage preview & post-submit breakdown (Department, Supporting Dept, Explainable Urgency + highlighted trigger phrases, Duplicate cluster link, Budget Priority Score).
   - Provide clarifications on flagged reports and track live worker updates and completion photo proof.

2. **Government Worker Portal (`/worker`)**
   - Strictly scoped access: workers can view and update **only** complaints assigned to them.
   - Displays ward/street location, lead + supporting departments, urgency explanation, and administrator instructions.
   - Update status (`Pending`, `In Progress`, `Resolved`), add resolution notes, and upload completion photographs.

3. **Administrator Portal (`/admin`)**
   - KPI summary cards (Total, Pending, In Progress, Resolved, High/Emergency, Incident Groups).
   - Recharts analytics (Department-wise & Ward-wise breakdowns) + interactive Leaflet OpenStreetMap marker map.
   - Assign complaints to workers with written instructions.
   - Approve or override AI department/urgency recommendations with a mandatory written reason logged in `audit_logs`.
   - Duplicate Incident Groups view (zero-deletion: preserves every citizen report and affected report count).
   - Explainable Complaint-to-Budget Priority Engine (0–100 score breakdown using synthetic cost estimates; never authorizes spending automatically).
   - Measured AI & Multilingual Performance tab + Fraud & Fairness Audit review flags (advisory indicators only).

4. **Tamil Nadu CM Helpline (External Reference)**
   - Displays **Tamil Nadu CM Helpline: 1100** linking to `https://cmhelpline.tnega.org/portal/en/home` clearly marked as an external government service, not a direct API integration.

---

## Installation & Running Locally

### 1. Backend Setup (FastAPI + ML)

```powershell
# From project root (MakkalVoice 2.0)
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

# Generate synthetic datasets, preprocess (group-split), and train ML models
backend\.venv\Scripts\python.exe scripts\generate_datasets.py
backend\.venv\Scripts\python.exe scripts\preprocess_datasets.py
backend\.venv\Scripts\python.exe backend\app\ml\train.py

# Start FastAPI backend (runs on http://127.0.0.1:8000)
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Frontend Setup (React + Vite)

```powershell
# In a second terminal from project root
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://127.0.0.1:5173` in your browser (Vite proxies `/api` and `/uploads` to `http://127.0.0.1:8000`).

---

## Demo Login Accounts

| Role | Email | Password |
|------|-------|----------|
| Citizen | `citizen@makkalvoice.in` | `Citizen@123` |
| Worker (Water Supply) | `worker.water@makkalvoice.gov` | `Worker@123` |
| Worker (Roads) | `worker.roads@makkalvoice.gov` | `Worker@123` |
| Administrator | `admin@makkalvoice.gov` | `Admin@123` |

*(One-click login buttons for all demo roles are also available on `/auth`.)*

---

## Datasets & Public Sources

- **Synthetic Datasets (`datasets/synthetic/`):**
  - `complaints.csv`: 600 synthetic complaints across 6 departments, 4 urgency levels, 12 wards, and multiple languages (`en`, `ta`, `ta-en`, `hi`, `te`).
  - `mixed_language_complaints.csv` / `mixed_language.csv`: 140 Tamil, Tanglish, Hindi, Hinglish, and Telugu complaints.
  - `duplicate_pairs.csv`: 60 intentional duplicate pairs with shared `duplicate_group_id`.
  - `urgency_dataset.csv` (600 rows), `budget_estimates.csv` (49 rows), `worker_activity.csv` (42 rows), `ward_statistics.csv` (12 rows).
- **Group-Aware Split (`datasets/processed/`):**
  - `GroupShuffleSplit` on `duplicate_group_id`: 468 train rows, 132 test rows, **0** group leakage.
- **Public Sources Inspected (`datasets/raw/` & `docs/dataset_sources.md`):**
  - NYC 311 (`erm2-nwe9`): 250-record API sample + official Data Dictionary `.xlsx` (`133` taxonomy-aligned rows in `datasets/processed/nyc_311_aligned_sample.csv`).
  - AI4Bharat IndicLID & IndicXlit: GitHub repository READMEs, licenses, and metadata saved.
  - AI4Bharat Samanantar: Project page inspected (multi-GB corpus not downloaded).
  - data.gov.in: Inspected; resource APIs require user registration & free `DATA_GOV_IN_API_KEY`.

---

## AI Models & Measured Evaluation

Evaluated strictly on the held-out group-split test set (`132` samples, `0` duplicate-group overlap) and `120` duplicate/non-duplicate pairs (`backend/app/ml/artifacts/metrics.json`):

- **Department Classifier** (`Word(1-2) + CharWB(3-5) TF-IDF + LogisticRegression`): Accuracy `1.0` (`100.0%`), Macro F1 `1.0`.
- **Urgency Classifier** (`Word(1-2) + CharWB(3-5) TF-IDF + LogisticRegression`): Accuracy `1.0` (`100.0%`), Macro F1 `1.0`.
- **Duplicate Detector** (`Char-Ngram TF-IDF Cosine Similarity` prototype, threshold `0.28`): Accuracy `0.8583` (`85.83%`), Precision `1.0`, Recall `0.7167`, F1 `0.835`.

### Known Limitations
1. Training/test data are generated from structured synthetic civic templates; real-world citizen phrasing is far noisier and will yield lower accuracy until fine-tuned on verified municipal archives.
2. Duplicate detection uses character n-gram TF-IDF + keyword transliteration hints rather than heavy cross-lingual transformer embeddings (e.g., LaBSE / MuRIL) for lightweight hackathon execution.
3. Repair cost estimates, worker bulk-closure alerts, and ward disparity reports use clearly labeled synthetic demonstration data.
4. Voice input uses the browser Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`), which depends on browser support and microphone permissions.
