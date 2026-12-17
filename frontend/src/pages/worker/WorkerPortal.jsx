import React, { useEffect, useState } from "react";
import { CheckCircle2, ClipboardList, FileImage, MapPin, Wrench } from "lucide-react";
import { PortalLayout } from "../../layouts/PortalLayout";
import { HighlightedText } from "../../components/HighlightedText";
import { StatusBadge, UrgencyBadge } from "../../components/StatusBadges";
import { api } from "../../services/api";
import { useAuth } from "../../hooks/useAuth";

export function WorkerPortal() {
  const { user } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [formState, setFormState] = useState({});
  const [savingId, setSavingId] = useState(null);
  const [feedback, setFeedback] = useState({});

  async function loadTasks() {
    setLoading(true);
    try {
      const list = await api.getWorkerComplaints();
      setTasks(list || []);
      const init = {};
      (list || []).forEach((c) => {
        init[c.id] = {
          status: c.status,
          worker_notes: c.worker_notes || "",
          file: null,
        };
      });
      setFormState(init);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTasks();
  }, []);

  async function handleUpdate(complaintId) {
    const st = formState[complaintId];
    if (!st) return;
    setSavingId(complaintId);
    setFeedback((f) => ({ ...f, [complaintId]: null }));
    try {
      const fd = new FormData();
      fd.append("status", st.status);
      fd.append("worker_notes", st.worker_notes || "");
      if (st.file) {
        fd.append("completion_image", st.file);
      }
      await api.updateWorkerComplaint(complaintId, fd);
      setFeedback((f) => ({
        ...f,
        [complaintId]: { ok: true, msg: "Task status & evidence updated." },
      }));
      await loadTasks();
    } catch (err) {
      setFeedback((f) => ({ ...f, [complaintId]: { ok: false, msg: err.message } }));
    } finally {
      setSavingId(null);
    }
  }

  return (
    <PortalLayout
      badge="Government Worker Portal"
      title={`${user?.name || "Field Officer"}`}
      subtitle={`Department: ${user?.department || "Field Operations"} · Access strictly scoped to complaints assigned to you.`}
    >
      {/* Worker Summary Bar */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">Assigned To Me</div>
          <div className="text-2xl font-extrabold text-navy-900 mt-1">{tasks.length}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">Active (Pending / In Progress)</div>
          <div className="text-2xl font-extrabold text-amber-600 mt-1">
            {tasks.filter((t) => t.status !== "Resolved").length}
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs text-slate-500">Completed / Resolved</div>
          <div className="text-2xl font-extrabold text-emerald-600 mt-1">
            {tasks.filter((t) => t.status === "Resolved").length}
          </div>
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-2xl p-8 text-center text-sm text-slate-500 border border-slate-200">
          Loading assigned field complaints...
        </div>
      ) : tasks.length === 0 ? (
        <div className="bg-white rounded-2xl p-10 text-center text-sm text-slate-500 border border-slate-200">
          No complaints are currently assigned to your account. When an Administrator assigns a
          complaint to you, it will appear here.
        </div>
      ) : (
        <div className="space-y-5">
          {tasks.map((c) => {
            const st = formState[c.id] || { status: c.status, worker_notes: "", file: null };
            const fb = feedback[c.id];
            return (
              <div
                key={c.id}
                className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 sm:p-6 grid grid-cols-1 lg:grid-cols-12 gap-6"
              >
                <div className="lg:col-span-7 space-y-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-xs font-mono font-bold text-teal-700">
                      {c.complaint_code}
                    </span>
                    <StatusBadge status={c.status} />
                    <UrgencyBadge urgency={c.final_urgency} />
                    <span className="text-xs font-semibold text-navy-900 bg-navy-50 px-2.5 py-0.5 rounded-full">
                      {c.final_department}
                    </span>
                    {c.secondary_department && (
                      <span className="text-xs text-slate-600 bg-slate-100 px-2 py-0.5 rounded-full">
                        Supporting: {c.secondary_department}
                      </span>
                    )}
                  </div>

                  <h3 className="text-lg font-bold text-navy-900">{c.title}</h3>
                  <div className="text-xs text-slate-500 flex items-center gap-1.5">
                    <MapPin className="w-3.5 h-3.5 text-teal-600" />
                    {c.ward} {c.street ? `· ${c.street}` : ""} · Priority Score:{" "}
                    <strong>{c.priority_score}/100</strong>
                  </div>

                  <p className="text-sm text-slate-700 bg-slate-50 p-3 rounded-lg border border-slate-100">
                    <HighlightedText text={c.description} highlights={c.urgency_highlights} />
                  </p>

                  {c.admin_instructions && (
                    <div className="p-3 rounded-lg bg-navy-50 border border-navy-200 text-xs text-navy-900">
                      <div className="font-bold flex items-center gap-1.5 mb-0.5">
                        <ClipboardList className="w-3.5 h-3.5 text-teal-700" />
                        Administrator Instructions
                      </div>
                      {c.admin_instructions}
                    </div>
                  )}

                  <div className="flex flex-wrap gap-4">
                    {c.image_url && (
                      <div>
                        <div className="text-[11px] font-semibold text-slate-500 mb-1">
                          Citizen Photo
                        </div>
                        <img
                          src={c.image_url}
                          alt="Citizen report"
                          className="h-24 w-36 object-cover rounded-lg border border-slate-200"
                        />
                      </div>
                    )}
                    {c.completion_image_url && (
                      <div>
                        <div className="text-[11px] font-semibold text-emerald-700 mb-1">
                          Uploaded Completion Photo
                        </div>
                        <img
                          src={c.completion_image_url}
                          alt="Completion"
                          className="h-24 w-36 object-cover rounded-lg border border-emerald-300"
                        />
                      </div>
                    )}
                  </div>
                </div>

                {/* Worker Action Panel */}
                <div className="lg:col-span-5 bg-slate-50 rounded-xl border border-slate-200 p-4 space-y-3">
                  <div className="font-bold text-sm text-navy-900 flex items-center gap-1.5">
                    <Wrench className="w-4 h-4 text-teal-600" />
                    Update Field Status & Evidence
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Status</label>
                    <select
                      value={st.status}
                      onChange={(e) =>
                        setFormState((prev) => ({
                          ...prev,
                          [c.id]: { ...st, status: e.target.value },
                        }))
                      }
                      className="w-full px-3 py-2 rounded-lg border border-slate-300 bg-white text-sm"
                    >
                      <option value="Pending">Pending</option>
                      <option value="In Progress">In Progress</option>
                      <option value="Resolved">Resolved</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">
                      Resolution / Field Notes
                    </label>
                    <textarea
                      rows={3}
                      value={st.worker_notes}
                      onChange={(e) =>
                        setFormState((prev) => ({
                          ...prev,
                          [c.id]: { ...st, worker_notes: e.target.value },
                        }))
                      }
                      placeholder="Describe repair work completed, materials replaced, or next step..."
                      className="w-full px-3 py-2 rounded-lg border border-slate-300 bg-white text-xs"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">
                      Upload Completion Photograph
                    </label>
                    <label className="flex items-center gap-2 px-3 py-2 rounded-lg border border-dashed border-slate-300 bg-white cursor-pointer text-xs text-slate-600">
                      <FileImage className="w-4 h-4 text-teal-600" />
                      <span className="truncate">
                        {st.file ? st.file.name : "Choose completion photo (PNG/JPG)"}
                      </span>
                      <input
                        type="file"
                        accept="image/*"
                        className="hidden"
                        onChange={(e) =>
                          setFormState((prev) => ({
                            ...prev,
                            [c.id]: { ...st, file: e.target.files?.[0] || null },
                          }))
                        }
                      />
                    </label>
                  </div>

                  {fb && (
                    <div
                      className={`text-xs p-2 rounded ${
                        fb.ok ? "bg-emerald-100 text-emerald-800" : "bg-red-100 text-red-700"
                      }`}
                    >
                      {fb.msg}
                    </div>
                  )}

                  <button
                    type="button"
                    disabled={savingId === c.id}
                    onClick={() => handleUpdate(c.id)}
                    className="w-full py-2.5 rounded-lg bg-teal-600 hover:bg-teal-500 disabled:opacity-60 text-white text-sm font-semibold inline-flex items-center justify-center gap-1.5"
                  >
                    <CheckCircle2 className="w-4 h-4" />
                    {savingId === c.id ? "Saving..." : "Save Status Update"}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </PortalLayout>
  );
}
