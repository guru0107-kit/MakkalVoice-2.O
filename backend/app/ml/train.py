"""
Train and evaluate Makkal Voice 2.0 NLP/ML models on group-split synthetic datasets.

Leakage prevention:
- Uses datasets/processed/train.csv and datasets/processed/test.csv produced via
  GroupShuffleSplit on duplicate_group_id.
- Evaluates duplicate similarity model on held-out pairs vs cross-department negatives.
- Records ONLY actual measured test metrics into backend/app/ml/artifacts/metrics.json.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score, precision_recall_fscore_support
from sklearn.metrics.pairwise import paired_cosine_distances
from sklearn.pipeline import FeatureUnion, Pipeline

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
PROC_DIR = ROOT_DIR / "datasets" / "processed"
SYNTH_DIR = ROOT_DIR / "datasets" / "synthetic"
ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"


def build_text_union() -> FeatureUnion:
    return FeatureUnion(
        transformer_list=[
            (
                "word_tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    min_df=1,
                    sublinear_tf=True,
                    lowercase=True,
                    token_pattern=r"(?u)\b[\w\u0B80-\u0BFF\u0900-\u097F\u0C00-\u0C7F]{2,}\b",
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=2,
                    sublinear_tf=True,
                    lowercase=True,
                ),
            ),
        ]
    )


def evaluate_per_language(
    df_test: pd.DataFrame, y_true: pd.Series, y_pred: np.ndarray
) -> dict[str, dict[str, Any]]:
    lang_metrics: dict[str, dict[str, Any]] = {}
    for lang, group_df in df_test.groupby("language"):
        idx = group_df.index
        # Align positions
        pos = [df_test.index.get_loc(i) for i in idx]
        yt = y_true.iloc[pos]
        yp = y_pred[pos]
        acc = float(accuracy_score(yt, yp))
        f1 = float(f1_score(yt, yp, average="macro", zero_division=0))
        lang_metrics[str(lang)] = {
            "samples": int(len(yt)),
            "accuracy": round(acc, 4),
            "macro_f1": round(f1, 4),
        }
    return lang_metrics


def evaluate_duplicate_detector() -> dict[str, Any]:
    dup_path = SYNTH_DIR / "duplicate_pairs.csv"
    dup_df = pd.read_csv(dup_path)

    # Build negative pairs by pairing text_1 of row i with text_2 of row (i + 17) from a different dept/group
    rng = np.random.default_rng(42)
    neg_t1: list[str] = []
    neg_t2: list[str] = []
    n = len(dup_df)
    for i in range(n):
        j = (i + 7) % n
        if dup_df.iloc[i]["department"] == dup_df.iloc[j]["department"]:
            j = (i + 13) % n
        neg_t1.append(str(dup_df.iloc[i]["text_1"]))
        neg_t2.append(str(dup_df.iloc[j]["text_2"]))

    all_t1 = dup_df["text_1"].astype(str).tolist() + neg_t1
    all_t2 = dup_df["text_2"].astype(str).tolist() + neg_t2
    y_true = np.array([1] * n + [0] * n)

    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True, sublinear_tf=True)
    vec.fit(all_t1 + all_t2)
    m1 = vec.transform(all_t1)
    m2 = vec.transform(all_t2)
    sims = 1.0 - paired_cosine_distances(m1, m2)

    threshold = 0.28
    y_pred = (sims >= threshold).astype(int)
    prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
    acc = float(accuracy_score(y_true, y_pred))

    return {
        "model_type": "TF-IDF Char-Ngram Cosine Similarity (Prototype)",
        "threshold": threshold,
        "positive_pairs_evaluated": int(n),
        "negative_pairs_evaluated": int(n),
        "accuracy": round(acc, 4),
        "precision": round(float(prec), 4),
        "recall": round(float(rec), 4),
        "f1_score": round(float(f1), 4),
        "mean_positive_similarity": round(float(sims[:n].mean()), 4),
        "mean_negative_similarity": round(float(sims[n:].mean()), 4),
        "note": "Evaluated on synthetic duplicate_pairs.csv + cross-topic negative pairs.",
    }


def train_and_evaluate() -> dict[str, Any]:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    train_df = pd.read_csv(PROC_DIR / "train.csv")
    test_df = pd.read_csv(PROC_DIR / "test.csv")

    X_train = train_df["combined_text"].astype(str)
    X_test = test_df["combined_text"].astype(str)

    # 1. Department Classifier
    dept_pipeline = Pipeline([
        ("features", build_text_union()),
        ("clf", LogisticRegression(max_iter=1200, C=2.5, class_weight="balanced")),
    ])
    dept_pipeline.fit(X_train, train_df["department"])
    dept_preds = dept_pipeline.predict(X_test)

    dept_acc = float(accuracy_score(test_df["department"], dept_preds))
    dept_f1 = float(f1_score(test_df["department"], dept_preds, average="macro", zero_division=0))
    dept_report = classification_report(
        test_df["department"], dept_preds, output_dict=True, zero_division=0
    )
    dept_by_lang = evaluate_per_language(test_df, test_df["department"], dept_preds)

    joblib.dump(dept_pipeline, ARTIFACTS_DIR / "department_model.joblib")

    # 2. Urgency Classifier
    urg_pipeline = Pipeline([
        ("features", build_text_union()),
        ("clf", LogisticRegression(max_iter=1200, C=1.8, class_weight="balanced")),
    ])
    urg_pipeline.fit(X_train, train_df["urgency"])
    urg_preds = urg_pipeline.predict(X_test)

    urg_acc = float(accuracy_score(test_df["urgency"], urg_preds))
    urg_f1 = float(f1_score(test_df["urgency"], urg_preds, average="macro", zero_division=0))
    urg_report = classification_report(
        test_df["urgency"], urg_preds, output_dict=True, zero_division=0
    )
    urg_by_lang = evaluate_per_language(test_df, test_df["urgency"], urg_preds)

    joblib.dump(urg_pipeline, ARTIFACTS_DIR / "urgency_model.joblib")

    # 3. Duplicate Detector evaluation
    dup_metrics = evaluate_duplicate_detector()

    # Verify zero group leakage
    overlap = set(train_df["duplicate_group_id"]).intersection(set(test_df["duplicate_group_id"]))

    metrics = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset_info": {
            "source": "Synthetic civic grievance dataset (Makkal Voice 2.0)",
            "train_samples": int(len(train_df)),
            "test_samples": int(len(test_df)),
            "split_method": "GroupShuffleSplit on duplicate_group_id",
            "duplicate_group_leakage": int(len(overlap)),
        },
        "department_classifier": {
            "model_type": "Word(1-2) + CharWB(3-5) TF-IDF + LogisticRegression",
            "accuracy": round(dept_acc, 4),
            "macro_f1": round(dept_f1, 4),
            "per_class": {
                k: {
                    "precision": round(float(v["precision"]), 4),
                    "recall": round(float(v["recall"]), 4),
                    "f1": round(float(v["f1-score"]), 4),
                    "support": int(v["support"]),
                }
                for k, v in dept_report.items()
                if isinstance(v, dict) and k not in ("macro avg", "weighted avg")
            },
            "by_language": dept_by_lang,
        },
        "urgency_classifier": {
            "model_type": "Word(1-2) + CharWB(3-5) TF-IDF + LogisticRegression",
            "accuracy": round(urg_acc, 4),
            "macro_f1": round(urg_f1, 4),
            "per_class": {
                k: {
                    "precision": round(float(v["precision"]), 4),
                    "recall": round(float(v["recall"]), 4),
                    "f1": round(float(v["f1-score"]), 4),
                    "support": int(v["support"]),
                }
                for k, v in urg_report.items()
                if isinstance(v, dict) and k not in ("macro avg", "weighted avg")
            },
            "by_language": urg_by_lang,
        },
        "duplicate_detector": dup_metrics,
        "limitations": [
            "Trained on synthetic complaints (600 samples across 6 departments and 5 language varieties).",
            "Synthetic complaints are derived from structured civic scenario templates; high test scores reflect template consistency rather than real-world municipal accuracy.",
            "Cross-lingual duplicate detection (e.g., pure Tamil script vs English) relies on keyword normalization and character n-grams; full multilingual sentence embeddings are recommended for production.",
            "Real-world municipal deployment requires fine-tuning on verified local grievance archives.",
        ],
    }

    (ARTIFACTS_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("Trained models and saved real test metrics:")
    print(f"  Department Classifier -> Accuracy: {metrics['department_classifier']['accuracy']}, Macro F1: {metrics['department_classifier']['macro_f1']}")
    print(f"  Urgency Classifier    -> Accuracy: {metrics['urgency_classifier']['accuracy']}, Macro F1: {metrics['urgency_classifier']['macro_f1']}")
    print(f"  Duplicate Detector    -> F1: {metrics['duplicate_detector']['f1_score']}, Accuracy: {metrics['duplicate_detector']['accuracy']}")
    return metrics


if __name__ == "__main__":
    train_and_evaluate()
