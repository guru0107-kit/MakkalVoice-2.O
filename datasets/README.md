# Makkal Voice 2.0 Datasets

This directory contains raw public dataset inspection artifacts (`raw/`), generated synthetic civic grievance datasets (`synthetic/`), and group-split ML-ready datasets (`processed/`).

> **Important Privacy & Ethics Notice:** All synthetic records are 100% fictional and contain zero real citizen personally identifiable information (PII). Synthetic cost estimates and audit logs are clearly labeled as demonstration data.

## 1. Synthetic Datasets (`datasets/synthetic/`)

Generated deterministically via `python scripts/generate_datasets.py`:

### `complaints.csv` (600 rows)
- `complaint_id`: Unique synthetic ID (`MV-00001` .. `MV-00600`)
- `title`: Short citizen-style issue summary
- `description`: Detailed description (including realistic spelling variations and multilingual text)
- `department`: Primary lead department (`Water Supply`, `Roads and Infrastructure`, `Electricity`, `Sanitation`, `Public Health`, `Police and Public Safety`)
- `secondary_department`: Supporting department (`None` if single-department)
- `urgency`: Urgency label (`Low`, `Medium`, `High`, `Emergency`)
- `area`: Neighborhood name
- `ward`: Municipal ward identifier (`Ward 1 - Adyar North` .. `Ward 12 - Sholinganallur`)
- `street`: Fictional street/road name
- `language`: Language tag (`en`, `ta`, `ta-en`, `hi`, `hi-en`, `te`)
- `days_pending`: Synthetic age of grievance in days
- `estimated_repair_cost`: Synthetic repair cost estimate in INR (clearly marked as estimate)
- `latitude`, `longitude`: Map coordinates within fictional ward bounds
- `duplicate_group_id`: Incident cluster ID used to keep near-duplicates together during train/test splitting

### `mixed_language_complaints.csv` & `mixed_language.csv` (140 rows each)
Same schema as `complaints.csv`, focused on Tamil (`ta`), Tamil-English (`ta-en`), Hindi (`hi`), Hindi-English (`hi-en`), and Telugu (`te`) civic complaints.

### `duplicate_pairs.csv` (60 rows)
- `pair_id`: Unique pair identifier (`PAIR-0001` .. `PAIR-0060`)
- `duplicate_group_id`: Shared cluster ID (`DUP-0001` .. `DUP-0060`)
- `complaint_id_1`, `text_1`: First phrasing of the issue
- `complaint_id_2`, `text_2`: Paraphrased or mixed-language second phrasing of the same issue
- `department`, `urgency`, `area`, `ward`, `language`
- `is_duplicate`: Binary label (`1`)

### `urgency_dataset.csv` (600 rows)
- `complaint_id`, `text`, `department`, `urgency`, `trigger_phrases`, `urgency_reason`, `language`, `duplicate_group_id`

### `budget_estimates.csv` (49 rows)
- `estimate_id`, `department`, `urgency`, `issue_archetype`, `secondary_department`, `min_cost_inr`, `max_cost_inr`, `avg_estimated_cost_inr`, `is_synthetic_estimate`

### `worker_activity.csv` (42 rows)
- Synthetic worker daily closure metrics (`worker_id`, `worker_name`, `department`, `ward`, `day_index`, `complaints_assigned`, `complaints_closed`, `avg_closure_minutes`, `photo_evidence_rate`, `is_synthetic_demo`) used to demonstrate Fraud & Fairness review flags.

### `ward_statistics.csv` (12 rows)
- Synthetic ward resolution metrics (`ward`, `area`, `total_complaints`, `resolved_complaints`, `resolution_rate_pct`, `avg_resolution_hours`, `latitude`, `longitude`, `is_synthetic_demo`).

## 2. Preprocessing (`datasets/processed/`)

Run `python scripts/preprocess_datasets.py`:
- Normalizes Unicode (`NFC`) and whitespace while preserving Tamil, Hindi, and Telugu scripts.
- Splits `complaints.csv` into `train.csv` and `test.csv` using `GroupShuffleSplit` on `duplicate_group_id` so near-duplicate complaints never leak across training and testing sets.
- Writes exact validation counts and leakage checks to `datasets/processed/preprocessing_summary.json`.
