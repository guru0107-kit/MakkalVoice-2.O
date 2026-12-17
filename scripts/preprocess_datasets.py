"""
Preprocess synthetic (and optional NYC 311 sample) datasets for Makkal Voice 2.0.

Key guarantees:
1. Preserves Tamil, Hindi, Telugu Unicode scripts and Romanized code-mixed text (Tanglish/Hinglish).
2. Splits train/test using GroupShuffleSplit on duplicate_group_id so near-duplicate complaints
   never leak across training and evaluation sets.
3. Validates all generated CSV files and records exact row counts.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

ROOT_DIR = Path(__file__).resolve().parent.parent
SYNTH_DIR = ROOT_DIR / "datasets" / "synthetic"
RAW_DIR = ROOT_DIR / "datasets" / "raw"
PROC_DIR = ROOT_DIR / "datasets" / "processed"

NYC_TO_MAKKAL_DEPT = {
    "WATER SYSTEM": "Water Supply",
    "WATER LEAK": "Water Supply",
    "PLUMBING": "Water Supply",
    "STREET CONDITION": "Roads and Infrastructure",
    "SIDEWALK CONDITION": "Roads and Infrastructure",
    "HIGHWAY CONDITION": "Roads and Infrastructure",
    "TRAFFIC SIGNAL CONDITION": "Police and Public Safety",
    "STREET LIGHT CONDITION": "Electricity",
    "ELECTRIC": "Electricity",
    "SANITATION CONDITION": "Sanitation",
    "DIRTY CONDITION": "Sanitation",
    "SEWER": "Sanitation",
    "RODENT": "Public Health",
    "FOOD ESTABLISHMENT": "Public Health",
    "NOISE - RESIDENTIAL": "Police and Public Safety",
    "NOISE - STREET/SIDEWALK": "Police and Public Safety",
    "ILLEGAL PARKING": "Police and Public Safety",
}


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    norm = unicodedata.normalize("NFC", text)
    norm = re.sub(r"\s+", " ", norm).strip()
    return norm


def preprocess_synthetic() -> dict[str, Any]:
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    complaints_path = SYNTH_DIR / "complaints.csv"
    df = pd.read_csv(complaints_path)

    df["title_clean"] = df["title"].astype(str).map(clean_text)
    df["description_clean"] = df["description"].astype(str).map(clean_text)
    df["combined_text"] = (df["title_clean"] + ". " + df["description_clean"]).str.strip()

    # Group-aware split so duplicate_group_id never leaks across train and test
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.22, random_state=42)
    train_idx, test_idx = next(splitter.split(df, df["department"], groups=df["duplicate_group_id"]))

    train_df = df.iloc[train_idx].copy()
    test_df = df.iloc[test_idx].copy()

    # Double-check zero group overlap
    overlap = set(train_df["duplicate_group_id"]).intersection(set(test_df["duplicate_group_id"]))
    assert len(overlap) == 0, f"Leakage detected in duplicate_group_id: {overlap}"

    train_df.to_csv(PROC_DIR / "train.csv", index=False)
    test_df.to_csv(PROC_DIR / "test.csv", index=False)

    # Validate other synthetic CSVs
    csv_counts = {}
    for csv_file in sorted(SYNTH_DIR.glob("*.csv")):
        sub = pd.read_csv(csv_file)
        csv_counts[csv_file.name] = len(sub)

    # Optional NYC 311 taxonomy alignment if sample was downloaded
    nyc_sample = RAW_DIR / "nyc_311" / "nyc_311_sample_250.json"
    nyc_mapped_count = 0
    if nyc_sample.exists():
        raw_records = json.loads(nyc_sample.read_text(encoding="utf-8"))
        mapped_rows = []
        for rec in raw_records:
            ctype = str(rec.get("complaint_type", "")).upper().strip()
            mapped_dept = NYC_TO_MAKKAL_DEPT.get(ctype)
            if mapped_dept:
                mapped_rows.append({
                    "source_id": rec.get("unique_key"),
                    "complaint_type": rec.get("complaint_type"),
                    "descriptor": rec.get("descriptor", ""),
                    "mapped_department": mapped_dept,
                    "borough": rec.get("borough", ""),
                })
        if mapped_rows:
            pd.DataFrame(mapped_rows).to_csv(PROC_DIR / "nyc_311_aligned_sample.csv", index=False)
            nyc_mapped_count = len(mapped_rows)

    summary = {
        "synthetic_csv_row_counts": csv_counts,
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "unique_train_groups": int(train_df["duplicate_group_id"].nunique()),
        "unique_test_groups": int(test_df["duplicate_group_id"].nunique()),
        "group_leakage_count": len(overlap),
        "department_distribution_train": train_df["department"].value_counts().to_dict(),
        "department_distribution_test": test_df["department"].value_counts().to_dict(),
        "nyc_311_aligned_rows": nyc_mapped_count,
    }
    (PROC_DIR / "preprocessing_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Preprocessing complete:")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    preprocess_synthetic()
