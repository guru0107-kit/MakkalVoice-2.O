import React from "react";

const URGENCY_STYLES = {
  Emergency: "bg-red-100 text-red-800 border-red-300",
  High: "bg-amber-100 text-amber-800 border-amber-300",
  Medium: "bg-sky-100 text-sky-800 border-sky-300",
  Low: "bg-slate-100 text-slate-700 border-slate-300",
};

const STATUS_STYLES = {
  Pending: "bg-amber-50 text-amber-800 border-amber-200",
  "In Progress": "bg-blue-50 text-blue-800 border-blue-200",
  Resolved: "bg-emerald-50 text-emerald-800 border-emerald-200",
};

const LANG_LABELS = {
  en: "English",
  ta: "Tamil (தமிழ்)",
  "ta-en": "Tamil-English (Tanglish)",
  hi: "Hindi (हिन्दी)",
  "hi-en": "Hindi-English",
  te: "Telugu (తెలుగు)",
};

export function UrgencyBadge({ urgency }) {
  const cls = URGENCY_STYLES[urgency] || URGENCY_STYLES.Medium;
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${cls}`}>
      {urgency}
    </span>
  );
}

export function StatusBadge({ status }) {
  const cls = STATUS_STYLES[status] || STATUS_STYLES.Pending;
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${cls}`}>
      {status}
    </span>
  );
}

export function LanguageBadge({ code }) {
  return (
    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-navy-50 text-navy-800 border border-navy-100">
      {LANG_LABELS[code] || code || "English"}
    </span>
  );
}

export function IntegrityBadge({ flag }) {
  if (!flag || flag === "none") return null;
  const isIrrelevant = flag === "review_irrelevant";
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${
        isIrrelevant
          ? "bg-purple-50 text-purple-800 border-purple-200"
          : "bg-orange-50 text-orange-800 border-orange-200"
      }`}
    >
      {isIrrelevant ? "Human Review Flagged" : "Clarification Invited"}
    </span>
  );
}
