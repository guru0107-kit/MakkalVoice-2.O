import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Legend,
} from "recharts";
import {
  AlertOctagon,
  BarChart3,
  Coins,
  Cpu,
  GitMerge,
  ListChecks,
  ShieldAlert,
  UserCheck,
  X,
} from "lucide-react";
import { PortalLayout } from "../../layouts/PortalLayout";
import { ComplaintMap } from "../../components/ComplaintMap";
import { HighlightedText } from "../../components/HighlightedText";
import { IntegrityBadge, LanguageBadge, StatusBadge, UrgencyBadge } from "../../components/StatusBadges";
import { api } from "../../services/api";

const DEPARTMENTS = [
  "Water Supply",
  "Roads and Infrastructure",
  "Electricity",
  "Sanitation",
  "Public Health",
  "Police and Public Safety",
];

const TABS = [
  { id: "overview", label: "Overview & Map", icon: BarChart3 },
  { id: "triage", label: "Triage & Dispatch", icon: ListChecks },
  { id: "duplicates", label: "Duplicate Groups", icon: GitMerge },
  { id: "budget", label: "Budget Engine", icon: Coins },
  { id: "ai", label: "AI & Multilingual", icon: Cpu },
  { id: "audit", label: "Fairness & Audit", icon: ShieldAlert },
];

export function AdminPortal() {
  const [dashboard, setDashboard] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState("overview");
  const [statusFilter, setStatusFilter] = useState("ALL");

  // Modals for Assign & Override
  const [assignModal, setAssignModal] = useState(null);
  const [selectedWorkerId, setSelectedWorkerId] = useState("");
  const [adminInstructions, setAdminInstructions] = useState("");

  const [overrideModal, setOverrideModal] = useState(null);
  const [overrideDept, setOverrideDept] = useState("");
  const [overrideUrgency, setOverrideUrgency] = useState("");
  const [overrideReason, setOverrideReason] = useState("");
  const [clearIntegrity, setClearIntegrity] = useState(false);

  const [actionError, setActionError] = useState("");
  const [actionSuccess, setActionSuccess] = useState("");

  async function loadAdminData() {
    setLoading(true);
    try {
      const [dash, mdl] = await Promise.all([api.getAdminDashboard(), api.getModelMetrics()]);
      setDashboard(dash);
      setMetrics(mdl);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAdminData();
  }, []);

  function openAssign(complaint) {
    setActionError("");
    setAssignModal(complaint);
    const matchingWorker =
      (dashboard?.workers || []).find((w) => w.department === complaint.final_department) ||
      dashboard?.workers?.[0];
    setSelectedWorkerId(String(complaint.assigned_worker_id || matchingWorker?.id || ""));
    setAdminInstructions(complaint.admin_instructions || "");
  }

  async function submitAssign(e) {
    e.preventDefault();
    setActionError("");
    try {
      await api.assignComplaint(assignModal.id, Number(selectedWorkerId), adminInstructions);
      setActionSuccess(`Assigned ${assignModal.complaint_code} to worker.`);
      setAssignModal(null);
      await loadAdminData();
    } catch (err) {
      setActionError(err.message);
    }
  }

  function openOverride(complaint) {
    setActionError("");
    setOverrideModal(complaint);
    setOverrideDept(complaint.final_department);
    setOverrideUrgency(complaint.final_urgency);
    setOverrideReason(complaint.admin_override_reason || "");
    setClearIntegrity(complaint.integrity_flag !== "none");
  }

  async function submitOverride(e) {
    e.preventDefault();
    setActionError("");
    try {
      await api.overrideComplaint(overrideModal.id, {
        final_department: overrideDept,
        final_urgency: overrideUrgency,
        override_reason: overrideReason,
        mark_integrity_clear: clearIntegrity,
      });
      setActionSuccess(`Saved AI review / override for ${overrideModal.complaint_code}.`);
      setOverrideModal(null);
      await loadAdminData();
    } catch (err) {
      setActionError(err.message);
    }
  }

  if (loading || !dashboard) {
    return (
      <PortalLayout badge="Administrator Portal" title="Municipal Command Center">
        <div className="bg-white rounded-2xl p-10 text-center text-sm text-slate-500 border border-slate-200">
          Loading governance analytics, AI metrics, and live queue...
        </div>
      </PortalLayout>
    );
  }

  const s = dashboard.summary;
  const filteredComplaints =
    statusFilter === "ALL"
      ? dashboard.complaints
      : dashboard.complaints.filter((c) => c.status === statusFilter);

  return (
    <PortalLayout
      badge="Administrator Portal"
      title="Municipal Triage & Governance Dashboard"
      subtitle="Monitor citywide grievances, review explainable AI decisions, dispatch field teams, and inspect budget & fairness reports."
    >
      {/* Top KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3.5 mb-6">
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">Total Complaints</div>
          <div className="text-2xl font-extrabold text-navy-900 mt-1">{s.total_complaints}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">Pending</div>
          <div className="text-2xl font-extrabold text-amber-600 mt-1">{s.pending_complaints}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">In Progress</div>
          <div className="text-2xl font-extrabold text-blue-600 mt-1">{s.in_progress_complaints}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">Resolved</div>
          <div className="text-2xl font-extrabold text-emerald-600 mt-1">{s.resolved_complaints}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">High / Emergency</div>
          <div className="text-2xl font-extrabold text-red-600 mt-1">{s.high_priority_complaints}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">Incident Groups</div>
          <div className="text-2xl font-extrabold text-teal-700 mt-1">
            {s.duplicate_incident_groups}
          </div>
        </div>
      </div>

      {actionSuccess && (
        <div className="mb-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-medium flex items-center justify-between">
          <span>{actionSuccess}</span>
          <button onClick={() => setActionSuccess("")} className="text-emerald-700 font-bold">
            Dismiss
          </button>
        </div>
      )}

      {/* Navigation Tabs */}
      <div className="flex flex-wrap gap-2 mb-6 border-b border-slate-200 pb-3">
        {TABS.map((t) => {
          const Icon = t.icon;
          const active = activeTab === t.id;
          return (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold transition-colors ${
                active
                  ? "bg-navy-900 text-white shadow-sm"
                  : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-100"
              }`}
            >
              <Icon className="w-4 h-4" />
              {t.label}
            </button>
          );
        })}
      </div>

      {/* TAB 1: Overview & Map */}
      {activeTab === "overview" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              <h3 className="font-bold text-navy-900 text-sm mb-3">
                Department-wise Complaint Statistics
              </h3>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={dashboard.department_stats} margin={{ bottom: 30 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="department" tick={{ fontSize: 10 }} interval={0} angle={-15} textAnchor="end" />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend wrapperStyle={{ fontSize: "11px" }} />
                    <Bar dataKey="pending" name="Pending" fill="#d97706" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="in_progress" name="In Progress" fill="#2563eb" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="resolved" name="Resolved" fill="#0d9488" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              <h3 className="font-bold text-navy-900 text-sm mb-3">Ward-wise Complaint Statistics</h3>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={dashboard.ward_stats} margin={{ bottom: 30 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="area" tick={{ fontSize: 10 }} interval={0} angle={-15} textAnchor="end" />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend wrapperStyle={{ fontSize: "11px" }} />
                    <Bar dataKey="total" name="Total" fill="#0b1f3a" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="high_emergency" name="High / Emergency" fill="#dc2626" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="resolved" name="Resolved" fill="#0d9488" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
            <h3 className="font-bold text-navy-900 text-sm mb-1">
              Live Complaint Location Map (Leaflet + OpenStreetMap)
            </h3>
            <p className="text-xs text-slate-500 mb-3">
              Click any marker to inspect ward location, assigned department, urgency, and priority score.
            </p>
            <ComplaintMap complaints={dashboard.complaints} height="380px" />
          </div>
        </div>
      )}

      {/* TAB 2: Triage & Dispatch */}
      {activeTab === "triage" && (
        <div className="space-y-4">
          <div className="bg-white rounded-xl p-4 border border-slate-200 flex flex-wrap items-center justify-between gap-3">
            <div className="text-sm font-bold text-navy-900">
              All Grievances (Sorted by Budget Priority Score)
            </div>
            <div className="flex gap-1.5">
              {["ALL", "Pending", "In Progress", "Resolved"].map((st) => (
                <button
                  key={st}
                  onClick={() => setStatusFilter(st)}
                  className={`px-3 py-1 rounded-full text-xs font-semibold border ${
                    statusFilter === st
                      ? "bg-navy-900 text-white border-navy-900"
                      : "bg-white text-slate-600 border-slate-300"
                  }`}
                >
                  {st}
                </button>
              ))}
            </div>
          </div>

          {filteredComplaints.map((c) => (
            <div
              key={c.id}
              className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3"
            >
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-xs font-mono font-bold text-teal-700">{c.complaint_code}</span>
                    <StatusBadge status={c.status} />
                    <UrgencyBadge urgency={c.final_urgency} />
                    <LanguageBadge code={c.language_detected} />
                    <IntegrityBadge flag={c.integrity_flag} />
                    {c.bounce_risk && (
                      <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200">
                        Bounce Risk
                      </span>
                    )}
                  </div>
                  <h4 className="font-bold text-navy-900 text-base">{c.title}</h4>
                  <div className="text-xs text-slate-500">
                    {c.ward} · Lead: <strong>{c.final_department}</strong> (
                    {Math.round(c.department_confidence * 100)}%)
                    {c.secondary_department && (
                      <span> · Supporting: {c.secondary_department}</span>
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <div className="text-right mr-2">
                    <div className="text-[11px] text-slate-500">Priority</div>
                    <div className="text-lg font-extrabold text-navy-900">{c.priority_score}/100</div>
                  </div>
                  <button
                    onClick={() => openAssign(c)}
                    className="px-3 py-2 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-xs font-semibold inline-flex items-center gap-1.5"
                  >
                    <UserCheck className="w-3.5 h-3.5" />
                    {c.assigned_worker_id ? "Reassign" : "Assign Worker"}
                  </button>
                  <button
                    onClick={() => openOverride(c)}
                    className="px-3 py-2 rounded-lg border border-slate-300 hover:bg-slate-50 text-navy-900 text-xs font-semibold"
                  >
                    Approve / Override AI
                  </button>
                </div>
              </div>

              <p className="text-xs text-slate-700 bg-slate-50 p-3 rounded-lg border border-slate-100">
                <HighlightedText text={c.description} highlights={c.urgency_highlights} />
              </p>

              <div className="flex flex-wrap gap-4 text-xs text-slate-600">
                <span>
                  <strong>AI Reason:</strong> {c.urgency_reason}
                </span>
                {c.assigned_worker_name && (
                  <span className="text-teal-800 font-semibold">
                    Assigned: {c.assigned_worker_name}
                  </span>
                )}
                {c.admin_override_reason && (
                  <span className="text-purple-800 font-medium">
                    Admin Review Note: {c.admin_override_reason}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* TAB 3: Duplicate Groups */}
      {activeTab === "duplicates" && (
        <div className="space-y-4">
          <div className="bg-teal-50 border border-teal-200 rounded-xl p-4 text-xs text-teal-900">
            <strong>Zero-Deletion Policy:</strong> Duplicate detection groups similar grievances
            under a single incident ID while preserving every individual citizen's report and
            displaying total affected reports.
          </div>

          {dashboard.duplicate_groups.map((grp) => (
            <div
              key={grp.duplicate_group_id}
              className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="font-mono font-bold text-sm text-navy-900">
                    {grp.duplicate_group_id}
                  </span>
                  <UrgencyBadge urgency={grp.urgency} />
                  <span className="text-xs text-slate-600">{grp.department} · {grp.ward}</span>
                </div>
                <span className="px-3 py-1 rounded-full bg-navy-900 text-white text-xs font-bold">
                  {grp.affected_reports} Affected Report{grp.affected_reports > 1 ? "s" : ""}
                </span>
              </div>

              <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs">
                <div className="text-[11px] font-bold uppercase text-teal-700 mb-1">
                  Original Complaint
                </div>
                <div className="font-semibold text-navy-900">
                  {grp.original_complaint.complaint_code}: {grp.original_complaint.title}
                </div>
                <div className="text-slate-500 mt-0.5">Status: {grp.original_complaint.status}</div>
              </div>

              {grp.related_complaints.length > 0 && (
                <div className="space-y-1.5 pl-4 border-l-2 border-teal-400">
                  <div className="text-[11px] font-bold uppercase text-slate-500">
                    Related Citizen Reports ({grp.related_complaints.length})
                  </div>
                  {grp.related_complaints.map((rel) => (
                    <div
                      key={rel.id}
                      className="text-xs p-2.5 rounded-lg bg-white border border-slate-200 flex items-center justify-between gap-2"
                    >
                      <span>
                        <strong>{rel.complaint_code}:</strong> {rel.title}
                      </span>
                      <span className="text-[11px] text-slate-500 shrink-0">
                        Sim: {rel.similarity} · {rel.status}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* TAB 4: Budget Priority Engine */}
      {activeTab === "budget" && (
        <div className="space-y-4">
          <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-xs text-amber-900">
            <strong>Human-in-the-Loop Budget Policy:</strong> All repair costs shown below are{" "}
            <strong>synthetic demonstration estimates</strong>. Priority scores (0–100) assist
            administrators—the AI never automatically authorizes or decides government spending.
          </div>

          {dashboard.budget_recommendations.map((b) => {
            const bd = b.priority_breakdown || {};
            return (
              <div
                key={b.id}
                className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-bold text-teal-700">
                        {b.complaint_code}
                      </span>
                      <UrgencyBadge urgency={b.final_urgency} />
                      <StatusBadge status={b.status} />
                    </div>
                    <h4 className="font-bold text-navy-900 mt-1">{b.title}</h4>
                    <div className="text-xs text-slate-500">
                      {b.final_department} · {b.ward} · Synthetic Est. Cost:{" "}
                      <strong>₹{Number(b.estimated_repair_cost).toLocaleString("en-IN")}</strong>{" "}
                      <span className="text-[11px] italic">(Synthetic Estimate)</span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-extrabold text-navy-900">{b.priority_score}/100</div>
                    <div className="text-[11px] text-slate-500">Explainable Priority Score</div>
                  </div>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5 text-xs">
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Urgency</div>
                    <div className="font-bold text-navy-900">
                      {bd.urgency_points ?? 0} / {bd.urgency_max ?? 35}
                    </div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Affected ({bd.affected_reports_count ?? 1})</div>
                    <div className="font-bold text-navy-900">
                      {bd.affected_reports_points ?? 0} / {bd.affected_reports_max ?? 20}
                    </div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Days Pending ({bd.days_pending ?? 0}d)</div>
                    <div className="font-bold text-navy-900">
                      {bd.pending_days_points ?? 0} / {bd.pending_days_max ?? 15}
                    </div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Multi-Dept Risk</div>
                    <div className="font-bold text-navy-900">
                      {bd.multi_dept_coordination_points ?? 0} / {bd.multi_dept_max ?? 10}
                    </div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Cost-Effectiveness</div>
                    <div className="font-bold text-navy-900">
                      {bd.cost_effectiveness_points ?? 0} / {bd.cost_effectiveness_max ?? 20}
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* TAB 5: AI & Multilingual Evaluation */}
      {activeTab === "ai" && (
        <div className="space-y-6">
          {!metrics || metrics.status === "not_trained" ? (
            <div className="bg-white rounded-2xl p-6 border border-slate-200 text-sm text-slate-600">
              {metrics?.note || "Evaluation metrics unavailable."}
            </div>
          ) : (
            <>
              <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
                <h3 className="font-bold text-navy-900 text-base mb-1">
                  Measured Model Performance (Group-Split Held-Out Test Set)
                </h3>
                <p className="text-xs text-slate-500 mb-4">
                  Split via {metrics.dataset_info?.split_method} · Train:{" "}
                  {metrics.dataset_info?.train_samples} rows · Test:{" "}
                  {metrics.dataset_info?.test_samples} rows · Duplicate Group Leakage:{" "}
                  <strong>{metrics.dataset_info?.duplicate_group_leakage}</strong>
                </p>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="p-4 rounded-xl bg-navy-50 border border-navy-100">
                    <div className="text-xs font-semibold text-navy-800">Department Classifier</div>
                    <div className="text-2xl font-extrabold text-navy-900 mt-1">
                      {(metrics.department_classifier.accuracy * 100).toFixed(1)}% Acc
                    </div>
                    <div className="text-xs text-teal-700 font-semibold">
                      Macro F1: {(metrics.department_classifier.macro_f1 * 100).toFixed(1)}%
                    </div>
                    <div className="text-[11px] text-slate-500 mt-1">
                      {metrics.department_classifier.model_type}
                    </div>
                  </div>

                  <div className="p-4 rounded-xl bg-navy-50 border border-navy-100">
                    <div className="text-xs font-semibold text-navy-800">Urgency Classifier</div>
                    <div className="text-2xl font-extrabold text-navy-900 mt-1">
                      {(metrics.urgency_classifier.accuracy * 100).toFixed(1)}% Acc
                    </div>
                    <div className="text-xs text-teal-700 font-semibold">
                      Macro F1: {(metrics.urgency_classifier.macro_f1 * 100).toFixed(1)}%
                    </div>
                    <div className="text-[11px] text-slate-500 mt-1">
                      {metrics.urgency_classifier.model_type}
                    </div>
                  </div>

                  <div className="p-4 rounded-xl bg-navy-50 border border-navy-100">
                    <div className="text-xs font-semibold text-navy-800">Duplicate Detector</div>
                    <div className="text-2xl font-extrabold text-navy-900 mt-1">
                      {(metrics.duplicate_detector.f1_score * 100).toFixed(1)}% F1
                    </div>
                    <div className="text-xs text-teal-700 font-semibold">
                      Precision: {(metrics.duplicate_detector.precision * 100).toFixed(1)}% · Recall:{" "}
                      {(metrics.duplicate_detector.recall * 100).toFixed(1)}%
                    </div>
                    <div className="text-[11px] text-slate-500 mt-1">
                      {metrics.duplicate_detector.model_type}
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
                <h3 className="font-bold text-navy-900 text-sm mb-3">
                  Language-Wise Measured Performance (Department Model)
                </h3>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 text-slate-600 border-b border-slate-200">
                      <tr>
                        <th className="py-2.5 px-3">Language</th>
                        <th className="py-2.5 px-3">Test Samples</th>
                        <th className="py-2.5 px-3">Dept Accuracy</th>
                        <th className="py-2.5 px-3">Dept Macro F1</th>
                        <th className="py-2.5 px-3">Urgency Accuracy</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {Object.entries(metrics.department_classifier.by_language || {}).map(
                        ([lang, vals]) => {
                          const urgVals = metrics.urgency_classifier.by_language?.[lang] || {};
                          return (
                            <tr key={lang}>
                              <td className="py-2.5 px-3 font-semibold">
                                <LanguageBadge code={lang} />
                              </td>
                              <td className="py-2.5 px-3">{vals.samples}</td>
                              <td className="py-2.5 px-3 font-bold text-navy-900">
                                {(vals.accuracy * 100).toFixed(1)}%
                              </td>
                              <td className="py-2.5 px-3">{(vals.macro_f1 * 100).toFixed(1)}%</td>
                              <td className="py-2.5 px-3">
                                {urgVals.accuracy != null
                                  ? `${(urgVals.accuracy * 100).toFixed(1)}%`
                                  : "N/A"}
                              </td>
                            </tr>
                          );
                        }
                      )}
                    </tbody>
                  </table>
                </div>

                {metrics.limitations && (
                  <div className="mt-4 p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-600 space-y-1">
                    <div className="font-semibold text-navy-900">Known Limitations:</div>
                    {metrics.limitations.map((lim, i) => (
                      <div key={i}>• {lim}</div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      )}

      {/* TAB 6: Fairness & Fraud Audit */}
      {activeTab === "audit" && (
        <div className="space-y-6">
          <div className="bg-purple-50 border border-purple-200 rounded-xl p-4 text-xs text-purple-900">
            <strong>Advisory Review Indicators Only:</strong> {dashboard.fairness_audit.disclaimer}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
              <h3 className="font-bold text-navy-900 text-sm flex items-center gap-1.5">
                <AlertOctagon className="w-4 h-4 text-amber-600" />
                Bulk Closure Review Flags (Synthetic Worker Log)
              </h3>
              {dashboard.fairness_audit.worker_review_flags.map((flag, i) => (
                <div
                  key={i}
                  className="p-3.5 rounded-xl bg-amber-50/70 border border-amber-200 text-xs space-y-1"
                >
                  <div className="font-bold text-navy-900">
                    {flag.worker_name} ({flag.worker_id}) · {flag.department}
                  </div>
                  <div className="text-amber-800 font-semibold">{flag.metric}</div>
                  <div className="text-slate-700">{flag.explanation}</div>
                </div>
              ))}
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
              <h3 className="font-bold text-navy-900 text-sm flex items-center gap-1.5">
                <ShieldAlert className="w-4 h-4 text-purple-600" />
                Ward Resolution Equity Flags (Synthetic Ward Stats)
              </h3>
              {dashboard.fairness_audit.ward_disparity_flags.map((wf, i) => (
                <div
                  key={i}
                  className="p-3.5 rounded-xl bg-purple-50/70 border border-purple-200 text-xs space-y-1"
                >
                  <div className="font-bold text-navy-900">{wf.ward}</div>
                  <div className="text-purple-800 font-semibold">
                    Avg Resolution: {wf.avg_resolution_hours}h (Citywide baseline:{" "}
                    {wf.baseline_avg_hours}h) · Resolution rate: {wf.resolution_rate_pct}%
                  </div>
                  <div className="text-slate-700">{wf.explanation}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
            <h3 className="font-bold text-navy-900 text-sm mb-3">Security & Action Audit Logs</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-600 border-b border-slate-200">
                  <tr>
                    <th className="py-2 px-3">Timestamp</th>
                    <th className="py-2 px-3">Actor</th>
                    <th className="py-2 px-3">Action</th>
                    <th className="py-2 px-3">Target</th>
                    <th className="py-2 px-3">Details</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {dashboard.audit_logs.map((log) => (
                    <tr key={log.id}>
                      <td className="py-2 px-3 text-slate-500 whitespace-nowrap">
                        {new Date(log.created_at).toLocaleString()}
                      </td>
                      <td className="py-2 px-3 font-medium">
                        {log.actor_email} ({log.actor_role})
                      </td>
                      <td className="py-2 px-3 font-mono text-[11px] text-teal-800">{log.action}</td>
                      <td className="py-2 px-3 font-semibold">{log.target_id}</td>
                      <td className="py-2 px-3 text-slate-600">{log.details}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Assign Worker Modal */}
      {assignModal && (
        <div className="fixed inset-0 bg-navy-950/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-navy-900">
                Assign {assignModal.complaint_code} to Worker
              </h3>
              <button onClick={() => setAssignModal(null)}>
                <X className="w-5 h-5 text-slate-400" />
              </button>
            </div>
            {actionError && <div className="text-xs text-red-600">{actionError}</div>}
            <form onSubmit={submitAssign} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Select Government Worker
                </label>
                <select
                  required
                  value={selectedWorkerId}
                  onChange={(e) => setSelectedWorkerId(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
                >
                  {dashboard.workers.map((w) => (
                    <option key={w.id} value={w.id}>
                      {w.name} — {w.department} (Active: {w.assigned_count})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Administrator Instructions
                </label>
                <textarea
                  rows={3}
                  value={adminInstructions}
                  onChange={(e) => setAdminInstructions(e.target.value)}
                  placeholder="Provide field dispatch instructions, safety precautions, or inter-dept coordination notes..."
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setAssignModal(null)}
                  className="px-4 py-2 rounded-lg border border-slate-300 text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold"
                >
                  Confirm Assignment
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Override / Approve AI Modal */}
      {overrideModal && (
        <div className="fixed inset-0 bg-navy-950/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-navy-900">
                Approve or Override AI ({overrideModal.complaint_code})
              </h3>
              <button onClick={() => setOverrideModal(null)}>
                <X className="w-5 h-5 text-slate-400" />
              </button>
            </div>
            {actionError && <div className="text-xs text-red-600">{actionError}</div>}
            <form onSubmit={submitOverride} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Final Department
                </label>
                <select
                  value={overrideDept}
                  onChange={(e) => setOverrideDept(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
                >
                  {DEPARTMENTS.map((d) => (
                    <option key={d} value={d}>
                      {d}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Final Urgency
                </label>
                <select
                  value={overrideUrgency}
                  onChange={(e) => setOverrideUrgency(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
                >
                  {["Low", "Medium", "High", "Emergency"].map((u) => (
                    <option key={u} value={u}>
                      {u}
                    </option>
                  ))}
                </select>
              </div>
              {overrideModal.integrity_flag !== "none" && (
                <label className="flex items-center gap-2 text-xs text-slate-700">
                  <input
                    type="checkbox"
                    checked={clearIntegrity}
                    onChange={(e) => setClearIntegrity(e.target.checked)}
                  />
                  Mark integrity review flag as cleared
                </label>
              )}
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Written Reason (Required for Audit Log) <span className="text-red-500">*</span>
                </label>
                <textarea
                  rows={3}
                  required
                  minLength={5}
                  value={overrideReason}
                  onChange={(e) => setOverrideReason(e.target.value)}
                  placeholder="Explain why you approved or modified the AI recommendation..."
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setOverrideModal(null)}
                  className="px-4 py-2 rounded-lg border border-slate-300 text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold"
                >
                  Save Decision
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PortalLayout>
  );
}
