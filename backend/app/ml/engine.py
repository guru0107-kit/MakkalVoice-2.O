"""
Inference, validation, explainability, duplicate grouping, and budget scoring engine
for Makkal Voice 2.0.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"

WARDS_METADATA = [
    {"ward": "Ward 1 - Adyar North", "area": "Adyar", "lat": 13.0067, "lng": 80.2572},
    {"ward": "Ward 2 - Anna Nagar West", "area": "Anna Nagar", "lat": 13.0850, "lng": 80.2101},
    {"ward": "Ward 3 - Mylapore East", "area": "Mylapore", "lat": 13.0368, "lng": 80.2676},
    {"ward": "Ward 4 - Tambaram Central", "area": "Tambaram", "lat": 12.9249, "lng": 80.1000},
    {"ward": "Ward 5 - Velachery South", "area": "Velachery", "lat": 12.9815, "lng": 80.2180},
    {"ward": "Ward 6 - T. Nagar Market", "area": "T. Nagar", "lat": 13.0418, "lng": 80.2341},
    {"ward": "Ward 7 - Royapuram Harbour", "area": "Royapuram", "lat": 13.1137, "lng": 80.2954},
    {"ward": "Ward 8 - Guindy Industrial", "area": "Guindy", "lat": 13.0067, "lng": 80.2206},
    {"ward": "Ward 9 - Kodambakkam", "area": "Kodambakkam", "lat": 13.0521, "lng": 80.2255},
    {"ward": "Ward 10 - Perambur", "area": "Perambur", "lat": 13.1185, "lng": 80.2330},
    {"ward": "Ward 11 - Ambattur", "area": "Ambattur", "lat": 13.1143, "lng": 80.1548},
    {"ward": "Ward 12 - Sholinganallur", "area": "Sholinganallur", "lat": 12.9010, "lng": 80.2279},
]

TANGLISH_TOKENS = {
    "thanni", "aagi", "aaguthu", "iruku", "varala", "kuppai", "thotti", "kosu",
    "udainju", "vizhunthu", "bayama", "romba", "pakathula", "veetukulla", "pallam",
    "eriyala", "naatham", "thollai", "kashtam", "pannunga", "anupunga", "arunthu",
}
HINGLISH_TOKENS = {
    "paani", "sadak", "bijli", "kachra", "nahi", "kharab", "andhera", "ganda",
    "bahut", "dikkat", "band", "toot", "gaya", "raha", "hai",
}
TENGLISH_TOKENS = {
    "neeru", "chetha", "rodd", "karentu", "domalu", "cheyyandi", "vasthundi",
}

# Cross-lingual normalization hints used ONLY for similarity comparison (not stored over citizen text)
TRANSLIT_MAP = {
    "thanni": "water",
    "udainju": "broken leak burst",
    "aagi": "causing",
    "aaguthu": "happening",
    "kuppai": "garbage waste",
    "thotti": "bin dumpster",
    "kosu": "mosquito",
    "pallam": "pothole pit",
    "veetukulla": "inside house home",
    "paani": "water",
    "bijli": "electricity power",
    "kachra": "garbage",
    "sadak": "road",
    "குடிநீர்": "drinking water",
    "குழாய்": "pipe",
    "சாலை": "road",
    "மின்கம்பி": "electric wire",
    "குப்பை": "garbage",
    "டெங்கு": "dengue",
    "கொசு": "mosquito",
}

SPAM_OR_OFFTOPIC_PHRASES = [
    "buy crypto", "free bitcoin", "lottery winner", "click this link", "http://", "https://",
    "subscribe my channel", "happy birthday", "movie ticket", "ipl match score", "discount coupon",
    "earn money fast", "casino", "betting",
]

CIVIC_VOCAB_HINTS = {
    "water", "pipe", "leak", "leek", "leekage", "drain", "drainage", "sewage", "sewer", "tap",
    "road", "pothole", "pothol", "sinkhole", "footpath", "bridge", "street", "asphalt", "traffic",
    "electric", "electrcity", "power", "wire", "cable", "pole", "transformer", "light", "streetlight",
    "garbage", "garbag", "waste", "trash", "bin", "clean", "toilet", "sanitation", "smell", "odor",
    "health", "dengue", "mosquito", "mosqito", "fever", "clinic", "vaccine", "dog", "food", "hospital",
    "police", "crime", "theft", "snatching", "safety", "accident", "signal", "parking", "cctv", "patrol",
    "thanni", "kuppai", "kosu", "pallam", "paani", "bijli", "sadak", "kachra",
    "குடிநீர்", "சாலை", "மின்கம்பி", "குப்பை", "கொசு", "தண்ணீர்", "पानी", "सड़क", "बिजली", "నీరు", "రోడ్డు",
}

DEPT_SECONDARY_CUES = {
    "Water Supply": ["water", "pipe", "tap", "tanker", "drinking", "thanni", "paani", "குடிநீர்", "தண்ணீர்"],
    "Roads and Infrastructure": ["road", "asphalt", "pothole", "sinkhole", "bridge", "footpath", "paver", "damaging the road", "damaging road", "சாலை", "pallam", "sadak"],
    "Electricity": ["electric", "wire", "spark", "transformer", "power", "voltage", "streetlight", "pole", "current", "மின்கம்பி", "bijli"],
    "Sanitation": ["garbage", "waste", "sewage", "drain", "drainage", "bin", "toilet", "stink", "stench", "kuppai", "kachra", "குப்பை"],
    "Public Health": ["dengue", "mosquito", "fever", "illness", "contaminated", "stomach", "clinic", "vaccine", "carcass", "medical", "kosu", "டெங்கு"],
    "Police and Public Safety": ["police", "patrol", "snatching", "harassment", "traffic", "signal", "accident", "crime", "cctv", "unsafe", "security"],
}

URGENCY_CUES = {
    "Emergency": [
        "burst", "flooding", "sparking", "live wire", "snapped", "fire", "blast", "sinkhole",
        "cave-in", "collapsed", "raw sewage", "dengue", "outbreak", "electrocution", "hit-and-run",
        "chain snatching", "violence", "medical waste", "syringes", "sewage mixing", "contaminat",
        "உடனடி", "தீப்பொறி", "அறுந்து", "டெங்கு", "spark", "arunthu", "collapse",
    ],
    "High": [
        "leak", "leekage", "eroding", "damaging", "potholes", "accidents", "skids", "no water",
        "five days", "4 days", "5 days", "6 days", "overflowing", "leaning", "voltage", "outage",
        "mosquito", "viral fever", "malfunctioning", "harassment", "broken", "trapping",
        "udainju", "vizhunthu", "varala", "adigam", "kashtam",
    ],
    "Medium": [
        "low pressure", "irregular", "flickering", "uneven", "footpath", "parking", "cctv",
        "dark", "streetlights not working", "open junction", "shortage", "stray dog", "faded",
    ],
    "Low": [
        "repainting", "rusty", "signboard", "trimming", "leaves", "request", "awareness camp",
        "notice", "cones", "chipped", "missing lid", "extra bin",
    ],
}

SYNTHETIC_COST_BASE = {
    ("Water Supply", "Emergency"): 85000,
    ("Water Supply", "High"): 35000,
    ("Water Supply", "Medium"): 12000,
    ("Water Supply", "Low"): 4000,
    ("Roads and Infrastructure", "Emergency"): 145000,
    ("Roads and Infrastructure", "High"): 48000,
    ("Roads and Infrastructure", "Medium"): 18000,
    ("Roads and Infrastructure", "Low"): 4500,
    ("Electricity", "Emergency"): 65000,
    ("Electricity", "High"): 42000,
    ("Electricity", "Medium"): 13000,
    ("Electricity", "Low"): 4000,
    ("Sanitation", "Emergency"): 55000,
    ("Sanitation", "High"): 24000,
    ("Sanitation", "Medium"): 9500,
    ("Sanitation", "Low"): 3500,
    ("Public Health", "Emergency"): 60000,
    ("Public Health", "High"): 25000,
    ("Public Health", "Medium"): 16000,
    ("Public Health", "Low"): 5500,
    ("Police and Public Safety", "Emergency"): 50000,
    ("Police and Public Safety", "High"): 26000,
    ("Police and Public Safety", "Medium"): 11000,
    ("Police and Public Safety", "Low"): 3500,
}


class ComplaintValidationError(ValueError):
    """Raised when a complaint is empty, meaningless, or gibberish."""


class GrievanceAIEngine:
    def __init__(self) -> None:
        self.dept_model = None
        self.urg_model = None
        self.metrics: dict[str, Any] = {}
        self.load_models()

    def load_models(self) -> None:
        dept_path = ARTIFACTS_DIR / "department_model.joblib"
        urg_path = ARTIFACTS_DIR / "urgency_model.joblib"
        metrics_path = ARTIFACTS_DIR / "metrics.json"
        if dept_path.exists():
            self.dept_model = joblib.load(dept_path)
        if urg_path.exists():
            self.urg_model = joblib.load(urg_path)
        if metrics_path.exists():
            self.metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    def validate_and_check_integrity(self, title: str, description: str) -> tuple[str, str | None]:
        """
        Validate complaint quality without penalizing typos, mixed-language text, or missing photos.
        Returns (integrity_flag, integrity_note). Raises ComplaintValidationError for empty/gibberish.
        """
        t = (title or "").strip()
        d = (description or "").strip()
        combined = f"{t} {d}".strip()

        if len(t) < 4 or len(d) < 8:
            raise ComplaintValidationError(
                "Please enter a clear complaint title (at least 4 characters) and description (at least 8 characters) so departments can locate and act on the issue."
            )

        # Check for repeated character spam or keyboard mash like "aaaaaa" or "1234567890"
        non_space = re.sub(r"\s+", "", combined)
        if len(set(non_space.lower())) <= 3:
            raise ComplaintValidationError(
                "Your submission appears to contain repeated characters rather than a civic issue. Please describe the public problem clearly."
            )

        words = re.findall(r"[\w\u0B80-\u0BFF\u0900-\u097F\u0C00-\u0C7F]+", combined.lower())
        if len(words) < 3:
            raise ComplaintValidationError(
                "Please provide at least a few words describing what happened and where."
            )

        if all(w.isdigit() for w in words):
            raise ComplaintValidationError(
                "Numbers alone cannot describe a grievance. Please describe the issue in Tamil, English, Hindi, Telugu, or mixed text."
            )

        # Check suspicious/off-topic content -> flag for human review (do NOT silently discard)
        lower = combined.lower()
        for phrase in SPAM_OR_OFFTOPIC_PHRASES:
            if phrase in lower:
                return (
                    "review_irrelevant",
                    f"Flagged for human review: contains promotional or off-topic phrase ('{phrase}').",
                )

        has_civic_hint = any(tok in lower for tok in CIVIC_VOCAB_HINTS)
        has_indic_script = bool(re.search(r"[\u0B80-\u0BFF\u0900-\u097F\u0C00-\u0C7F]", combined))
        if not has_civic_hint and not has_indic_script and len(words) < 6:
            return (
                "needs_clarification",
                "Short description without clear location or civic asset details. Citizen clarification invited (priority is not penalized).",
            )

        if not has_civic_hint and not has_indic_script:
            return (
                "review_irrelevant",
                "Flagged for human review: no clear civic infrastructure or public service terms detected.",
            )

        if len(words) < 6:
            return (
                "needs_clarification",
                "Brief report received. Adding landmark or street details helps faster field dispatch.",
            )

        return ("none", None)

    def detect_language(self, text: str) -> str:
        has_ta = bool(re.search(r"[\u0B80-\u0BFF]", text))
        has_hi = bool(re.search(r"[\u0900-\u097F]", text))
        has_te = bool(re.search(r"[\u0C00-\u0C7F]", text))
        has_en = bool(re.search(r"[A-Za-z]{2,}", text))

        if has_ta and has_en:
            return "ta-en"
        if has_ta:
            return "ta"
        if has_hi and has_en:
            return "hi-en"
        if has_hi:
            return "hi"
        if has_te:
            return "te"

        tokens = set(re.findall(r"[a-z]+", text.lower()))
        if tokens & TANGLISH_TOKENS:
            return "ta-en"
        if tokens & HINGLISH_TOKENS:
            return "hi-en"
        if tokens & TENGLISH_TOKENS:
            return "te"
        return "en"

    def predict_department(self, title: str, description: str) -> dict[str, Any]:
        text = f"{title}. {description}".strip()
        lower = text.lower()

        if self.dept_model is not None:
            probs = self.dept_model.predict_proba([text])[0]
            classes = list(self.dept_model.classes_)
            ranked = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)
            lead_dept, lead_conf = ranked[0][0], float(ranked[0][1])
            second_dept_ml, second_conf = ranked[1][0], float(ranked[1][1])
        else:
            lead_dept, lead_conf = "Water Supply", 0.5
            second_dept_ml, second_conf = "Roads and Infrastructure", 0.2

        # Detect explicit multi-department secondary responsibility (e.g., water leak damaging road)
        secondary_dept = None
        best_cue_hits = 0
        for dept, cues in DEPT_SECONDARY_CUES.items():
            if dept == lead_dept:
                continue
            hits = sum(1 for c in cues if c in lower)
            if hits > best_cue_hits:
                best_cue_hits = hits
                secondary_dept = dept

        if best_cue_hits == 0:
            secondary_dept = second_dept_ml if second_conf >= 0.22 else None

        # Bounce risk flag when ownership is shared or close between two departments
        margin = lead_conf - second_conf
        bounce_risk = bool(secondary_dept and (best_cue_hits >= 1 or margin < 0.22))
        bounce_reason = None
        if bounce_risk:
            bounce_reason = (
                f"Cross-department overlap between {lead_dept} and {secondary_dept} "
                f"(confidence gap {margin:.2f}). Clear lead ownership assigned to {lead_dept} to prevent inter-department bouncing."
            )

        return {
            "predicted_department": lead_dept,
            "department_confidence": round(lead_conf, 4),
            "secondary_department": secondary_dept,
            "bounce_risk": bounce_risk,
            "bounce_risk_reason": bounce_reason,
        }

    def predict_urgency(self, title: str, description: str, lead_department: str) -> dict[str, Any]:
        text = f"{title}. {description}".strip()
        lower = text.lower()

        if self.urg_model is not None:
            probs = self.urg_model.predict_proba([text])[0]
            classes = list(self.urg_model.classes_)
            ranked = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)
            pred_urg, pred_conf = ranked[0][0], float(ranked[0][1])
        else:
            pred_urg, pred_conf = "Medium", 0.5

        # Extract word-level feature contributions from trained model + domain cues present in text
        highlights: list[dict[str, Any]] = []
        seen_phrases: set[str] = set()

        # 1. Domain trigger phrases actually present in citizen's text
        for level in ("Emergency", "High", "Medium", "Low"):
            for cue in URGENCY_CUES[level]:
                if cue in lower and cue not in seen_phrases:
                    # Find actual casing substring in original text
                    m = re.search(re.escape(cue), text, flags=re.IGNORECASE)
                    matched_str = m.group(0) if m else cue
                    weight = 0.95 if level == "Emergency" else 0.75 if level == "High" else 0.5
                    highlights.append({"phrase": matched_str, "weight": weight, "cue_level": level})
                    seen_phrases.add(cue)

        # 2. Linear model positive word TF-IDF coefficients for predicted urgency class
        if self.urg_model is not None and len(highlights) < 5:
            try:
                features = self.urg_model.named_steps["features"]
                clf = self.urg_model.named_steps["clf"]
                word_vec = features.transformer_list[0][1]
                w_matrix = word_vec.transform([text])
                w_names = word_vec.get_feature_names_out()
                cls_idx = list(clf.classes_).index(pred_urg)
                # Word features occupy the first len(w_names) columns in FeatureUnion
                word_coefs = clf.coef_[cls_idx][: len(w_names)]
                scores = w_matrix.toarray()[0] * word_coefs
                top_indices = np.argsort(scores)[::-1]
                for idx in top_indices[:8]:
                    if scores[idx] <= 0.02:
                        break
                    term = str(w_names[idx])
                    if term in seen_phrases or len(term) < 3:
                        continue
                    m = re.search(re.escape(term), text, flags=re.IGNORECASE)
                    if m:
                        highlights.append({
                            "phrase": m.group(0),
                            "weight": round(float(min(0.99, scores[idx] * 2.5)), 2),
                            "cue_level": pred_urg,
                        })
                        seen_phrases.add(term)
                    if len(highlights) >= 6:
                        break
            except Exception:
                pass

        highlights = sorted(highlights, key=lambda h: h["weight"], reverse=True)[:5]

        # Build clear human-readable explanation (never referencing duplicate counts!)
        top_words = ", ".join(f"'{h['phrase']}'" for h in highlights[:3])
        if pred_urg == "Emergency":
            reason = (
                f"Classified as Emergency ({pred_conf*100:.0f}% confidence) due to immediate safety/health hazard indicators"
                + (f" ({top_words})." if top_words else f" in {lead_department}.")
            )
        elif pred_urg == "High":
            reason = (
                f"Classified as High urgency ({pred_conf*100:.0f}% confidence) because of active service failure or infrastructure damage"
                + (f" ({top_words})." if top_words else ".")
            )
        elif pred_urg == "Medium":
            reason = (
                f"Classified as Medium urgency ({pred_conf*100:.0f}% confidence) reflecting operational disruption requiring scheduled repair"
                + (f" ({top_words})." if top_words else ".")
            )
        else:
            reason = (
                f"Classified as Low urgency ({pred_conf*100:.0f}% confidence) as a routine maintenance or civic improvement request"
                + (f" ({top_words})." if top_words else ".")
            )

        return {
            "predicted_urgency": pred_urg,
            "urgency_confidence": round(pred_conf, 4),
            "urgency_reason": reason,
            "urgency_highlights": highlights,
        }

    def _normalize_for_similarity(self, text: str) -> str:
        lower = text.lower()
        extras = []
        for src, tgt in TRANSLIT_MAP.items():
            if src in lower:
                extras.append(tgt)
        return f"{lower} {' '.join(extras)}".strip()

    def detect_duplicate_group(
        self,
        title: str,
        description: str,
        ward: str,
        existing_complaints: list[Any],
        next_group_code: str,
    ) -> tuple[str, bool, float, str | None]:
        """
        Compare new complaint against existing complaints in SQLite.
        Preserves every individual complaint; links matching issues under shared duplicate_group_id.
        """
        if not existing_complaints:
            return next_group_code, True, 1.0, None

        query_norm = self._normalize_for_similarity(f"{title}. {description}")
        corpus = [
            self._normalize_for_similarity(f"{c.title}. {c.description}")
            for c in existing_complaints
        ]
        vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        matrix = vec.fit_transform([query_norm] + corpus)
        sims = cosine_similarity(matrix[0:1], matrix[1:])[0]

        best_idx = -1
        best_score = 0.0
        for idx, c in enumerate(existing_complaints):
            raw_sim = float(sims[idx])
            same_ward = (c.ward == ward)
            adj_sim = raw_sim + (0.10 if same_ward else 0.0)
            if adj_sim > best_score:
                best_score = adj_sim
                best_idx = idx

        # Threshold: 0.36 if boosted by same ward, or 0.48 across wards
        matched = existing_complaints[best_idx] if best_idx >= 0 else None
        threshold = 0.36 if (matched and matched.ward == ward) else 0.48
        if matched is not None and best_score >= threshold:
            return (
                matched.duplicate_group_id,
                False,
                round(min(0.99, best_score), 3),
                matched.complaint_code,
            )

        return next_group_code, True, 1.0, None

    def calculate_budget_priority(
        self,
        department: str,
        urgency: str,
        affected_reports_count: int,
        days_pending: int,
        has_secondary_dept: bool,
        estimated_cost: int | None = None,
    ) -> tuple[int, float, dict[str, Any]]:
        """
        Explainable Complaint-to-Budget priority engine (0-100).
        Uses synthetic estimated repair costs clearly marked as estimates.
        """
        cost = estimated_cost or SYNTHETIC_COST_BASE.get((department, urgency), 18000)

        urg_pts_map = {"Emergency": 35.0, "High": 25.0, "Medium": 15.0, "Low": 7.0}
        urgency_pts = urg_pts_map.get(urgency, 15.0)

        # Logarithmic affected-report weighting (capped at 20 pts)
        reports_pts = min(20.0, round(6.0 + 5.5 * math.log2(max(1, affected_reports_count)), 2))
        if affected_reports_count <= 1:
            reports_pts = 5.0

        # Days pending (capped at 15 pts)
        pending_pts = min(15.0, round(days_pending * 1.5, 2))

        # Multi-department / public-safety coordination factor (max 10 pts)
        multi_dept_pts = 10.0 if has_secondary_dept else 4.0

        # Cost-effectiveness: high impact per INR cost (max 20 pts)
        impact_base = urgency_pts + reports_pts
        cost_in_10k = max(0.3, cost / 10000.0)
        raw_ratio = impact_base / cost_in_10k
        cost_eff_pts = min(20.0, round(4.0 + raw_ratio * 1.2, 2))

        total = round(min(100.0, urgency_pts + reports_pts + pending_pts + multi_dept_pts + cost_eff_pts), 1)
        breakdown = {
            "urgency_points": urgency_pts,
            "urgency_max": 35,
            "affected_reports_points": reports_pts,
            "affected_reports_max": 20,
            "affected_reports_count": affected_reports_count,
            "pending_days_points": pending_pts,
            "pending_days_max": 15,
            "days_pending": days_pending,
            "multi_dept_coordination_points": multi_dept_pts,
            "multi_dept_max": 10,
            "cost_effectiveness_points": cost_eff_pts,
            "cost_effectiveness_max": 20,
            "estimated_repair_cost_inr": cost,
            "is_synthetic_estimate": True,
            "disclaimer": "Synthetic repair cost estimate for triage ranking only. Does not authorize or decide government spending.",
        }
        return cost, total, breakdown


ai_engine = GrievanceAIEngine()
