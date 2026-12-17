import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  Brain,
  CheckCircle2,
  Clock,
  FileImage,
  GitMerge,
  Info,
  Mic,
  MicOff,
  Send,
  Sparkles,
} from "lucide-react";
import { PortalLayout } from "../../layouts/PortalLayout";
import { HighlightedText } from "../../components/HighlightedText";
import { IntegrityBadge, LanguageBadge, StatusBadge, UrgencyBadge } from "../../components/StatusBadges";
import { api } from "../../services/api";
import { useAuth } from "../../hooks/useAuth";

export function CitizenPortal() {
  const { user } = useAuth();
  const [wards, setWards] = useState([]);
  const [complaints, setComplaints] = useState([]);
  const [loadingList, setLoadingList] = useState(true);

  // Form state
  const [ward, setWard] = useState(user?.ward || "Ward 1 - Adyar North");
  const [street, setStreet] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [imageFile, setImageFile] = useState(null);

  const [preview, setPreview] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState("");
  const [submitSuccess, setSubmitSuccess] = useState(null);

  // Voice input state
  const [listening, setListening] = useState(false);
  const [voiceNote, setVoiceNote] = useState("");

  // Filter & clarification state
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [clarifyInputs, setClarifyInputs] = useState({});
  const [clarifyStatus, setClarifyStatus] = useState({});

  async function loadData() {
    setLoadingList(true);
    try {
      const [meta, list] = await Promise.all([api.getMeta(), api.getMyComplaints()]);
      setWards(meta.wards || []);
      setComplaints(list || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingList(false);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  function handleVoiceInput() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setVoiceNote("Voice input is not supported in this browser. Please type in Tamil, English, Hindi, or Telugu.");
      return;
    }
    setVoiceNote("");
    const recognition = new SpeechRecognition();
    recognition.lang = "en-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    setListening(true);
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setDescription((prev) => (prev ? `${prev} ${transcript}` : transcript));
    };
    recognition.onerror = () => {
      setVoiceNote("Could not capture audio. Please check microphone permission or type directly.");
    };
    recognition.onend = () => setListening(false);
    recognition.start();
  }

  async function handlePreviewAI() {
    setFormError("");
    setPreviewLoading(true);
    try {
      const res = await api.analyzePreview({ title, description, ward });
      setPreview(res);
    } catch (err) {
      setPreview(null);
      setFormError(err.message);
    } finally {
      setPreviewLoading(false);
    }
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setFormError("");
    setSubmitSuccess(null);
    setSubmitting(true);
    try {
      const fd = new FormData();
      fd.append("title", title);
      fd.append("description", description);
      fd.append("ward", ward);
      fd.append("street", street);
      if (imageFile) {
        fd.append("image", imageFile);
      }
      const created = await api.submitComplaint(fd);
      setSubmitSuccess(created);
      setTitle("");
      setDescription("");
      setStreet("");
      setImageFile(null);
      setPreview(null);
      await loadData();
    } catch (err) {
      setFormError(err.message || "Could not submit complaint.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleClarifySubmit(complaintId) {
    const text = (clarifyInputs[complaintId] || "").trim();
    if (text.length < 5) {
      setClarifyStatus((s) => ({ ...s, [complaintId]: "Please enter at least 5 characters." }));
      return;
    }
    try {
      await api.clarifyComplaint(complaintId, text);
      setClarifyInputs((s) => ({ ...s, [complaintId]: "" }));
      setClarifyStatus((s) => ({ ...s, [complaintId]: "Clarification submitted!" }));
      await loadData();
    } catch (err) {
      setClarifyStatus((s) => ({ ...s, [complaintId]: err.message }));
    }
  }

  function fillDemoWaterLeak() {
    setWard("Ward 1 - Adyar North");
    setStreet("Gandhi Main Road");
    setTitle("Water pipe leak damaging road near Gandhi Main Road");
    setDescription(
      "Major drinking water pipeline leakage near Gandhi Main Road in Adyar has been flooding the street and breaking the asphalt road surface into deep potholes."
    );
    setFormError("");
  }

  const filteredComplaints =
    statusFilter === "ALL" ? complaints : complaints.filter((c) => c.status === statusFilter);

  return (
    <PortalLayout
      badge="Citizen Portal"
      title={`Welcome, ${user?.name || "Citizen"}`}
      subtitle="Submit complaints in English, Tamil, Hindi, Telugu, or mixed text—track AI routing and live resolution proof."
    >
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Submit New Complaint Form */}
        <section className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 shadow-sm p-5 sm:p-6">
          <div className="flex items-center justify-between gap-2 mb-4">
            <h2 className="text-lg font-bold text-navy-900">Report a Public Issue</h2>
            <button
              type="button"
              onClick={fillDemoWaterLeak}
              className="text-xs font-semibold text-teal-700 hover:text-teal-600 bg-teal-50 px-2.5 py-1 rounded border border-teal-200"
            >
              Fill Demo Case
            </button>
          </div>

          {formError && (
            <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs flex items-start gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{formError}</span>
            </div>
          )}

          {submitSuccess && (
            <div className="mb-4 p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs space-y-1.5">
              <div className="font-bold flex items-center gap-1.5 text-sm">
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                Submitted: {submitSuccess.complaint_code}
              </div>
              <div>
                Lead Dept: <strong>{submitSuccess.predicted_department}</strong> (
                {Math.round(submitSuccess.department_confidence * 100)}%)
                {submitSuccess.secondary_department && (
                  <span>
                    {" "}
                    · Supporting: <strong>{submitSuccess.secondary_department}</strong>
                  </span>
                )}
              </div>
              <div>
                Urgency: <strong>{submitSuccess.predicted_urgency}</strong> · Group:{" "}
                <strong>{submitSuccess.duplicate_group_id}</strong> ({submitSuccess.affected_reports_count} report
                {submitSuccess.affected_reports_count > 1 ? "s" : ""}) · Budget Score:{" "}
                <strong>{submitSuccess.priority_score}/100</strong>
              </div>
              {submitSuccess.integrity_flag !== "none" && (
                <div className="text-amber-800 font-medium">{submitSuccess.integrity_note}</div>
              )}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Ward / Area <span className="text-red-500">*</span>
              </label>
              <select
                value={ward}
                onChange={(e) => setWard(e.target.value)}
                required
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white focus:ring-2 focus:ring-teal-500 focus:outline-none"
              >
                {wards.map((w) => (
                  <option key={w.ward} value={w.ward}>
                    {w.ward}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Street / Landmark (Optional)
              </label>
              <input
                type="text"
                value={street}
                onChange={(e) => setStreet(e.target.value)}
                placeholder="e.g. Gandhi Main Road near Bus Stop"
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Complaint Title <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Water pipe leak damaging road / குடிநீர் குழாய் உடைப்பு"
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
              />
            </div>

            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="text-xs font-semibold text-slate-700">
                  Description (Tamil / English / Tanglish / Hindi / Telugu){" "}
                  <span className="text-red-500">*</span>
                </label>
                <button
                  type="button"
                  onClick={handleVoiceInput}
                  className={`inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded border ${
                    listening
                      ? "bg-red-50 text-red-700 border-red-300"
                      : "bg-slate-100 text-slate-700 border-slate-300 hover:bg-slate-200"
                  }`}
                >
                  {listening ? <MicOff className="w-3 h-3" /> : <Mic className="w-3 h-3" />}
                  {listening ? "Listening..." : "Voice Input"}
                </button>
              </div>
              <textarea
                rows={4}
                required
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Describe what happened, how severe it is, and who is affected. Spelling typos or mixed Tamil-English text are completely accepted."
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
              />
              {voiceNote && <p className="text-[11px] text-amber-700 mt-1">{voiceNote}</p>}
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Photo Evidence (Optional — complaints without photos are never rejected)
              </label>
              <label className="flex items-center gap-2 px-3 py-2 rounded-lg border border-dashed border-slate-300 bg-slate-50 hover:bg-slate-100 cursor-pointer text-xs text-slate-600">
                <FileImage className="w-4 h-4 text-teal-600" />
                <span className="truncate">
                  {imageFile ? imageFile.name : "Choose PNG / JPG photo (optional)"}
                </span>
                <input
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={(e) => setImageFile(e.target.files?.[0] || null)}
                />
              </label>
            </div>

            <div className="flex flex-wrap gap-2.5 pt-1">
              <button
                type="button"
                onClick={handlePreviewAI}
                disabled={previewLoading}
                className="px-4 py-2.5 rounded-lg border border-navy-900 text-navy-900 hover:bg-navy-50 text-xs font-semibold inline-flex items-center gap-1.5"
              >
                <Sparkles className="w-3.5 h-3.5 text-teal-600" />
                {previewLoading ? "Analyzing..." : "Preview AI Triage"}
              </button>
              <button
                type="submit"
                disabled={submitting}
                className="flex-1 px-4 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-800 disabled:opacity-60 text-white text-sm font-semibold inline-flex items-center justify-center gap-2"
              >
                <Send className="w-4 h-4" />
                {submitting ? "Submitting..." : "Submit Complaint"}
              </button>
            </div>
          </form>

          {/* AI Preview Card */}
          {preview && (
            <div className="mt-5 p-4 rounded-xl bg-navy-50/70 border border-navy-100 space-y-2.5 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-bold text-navy-900 inline-flex items-center gap-1.5">
                  <Brain className="w-4 h-4 text-teal-600" />
                  AI Triage Preview
                </span>
                <LanguageBadge code={preview.language_detected} />
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div className="bg-white p-2.5 rounded-lg border border-slate-200">
                  <div className="text-slate-500">Lead Department</div>
                  <div className="font-bold text-navy-900 mt-0.5">{preview.predicted_department}</div>
                  <div className="text-[11px] text-teal-700">
                    Confidence: {Math.round(preview.department_confidence * 100)}%
                  </div>
                </div>
                <div className="bg-white p-2.5 rounded-lg border border-slate-200">
                  <div className="text-slate-500">Urgency</div>
                  <div className="mt-0.5">
                    <UrgencyBadge urgency={preview.predicted_urgency} />
                  </div>
                  <div className="text-[11px] text-slate-600 mt-1">
                    Priority Score: <strong>{preview.priority_score}/100</strong>
                  </div>
                </div>
              </div>
              {preview.secondary_department && (
                <div className="text-slate-700">
                  Supporting Dept: <strong>{preview.secondary_department}</strong>
                  {preview.bounce_risk && (
                    <span className="ml-2 text-amber-700 font-semibold">(Bounce-risk flagged)</span>
                  )}
                </div>
              )}
              <div className="bg-white p-2.5 rounded-lg border border-slate-200">
                <div className="font-semibold text-navy-900 mb-1">Why this urgency?</div>
                <p className="text-slate-600">{preview.urgency_reason}</p>
                <div className="mt-1.5 text-slate-800 italic">
                  “<HighlightedText text={`${title}. ${description}`} highlights={preview.urgency_highlights} />”
                </div>
              </div>
              {preview.possible_duplicate && (
                <div className="p-2 rounded bg-sky-50 border border-sky-200 text-sky-900">
                  Similar issue detected ({preview.matched_complaint_code}, similarity{" "}
                  {preview.duplicate_similarity}). Your report will still be saved and linked!
                </div>
              )}
            </div>
          )}
        </section>

        {/* Citizen's Complaint History & Tracking */}
        <section className="lg:col-span-7 space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 sm:p-5 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold text-navy-900">My Submitted Complaints</h2>
              <p className="text-xs text-slate-500">
                Track AI classification, multi-department ownership, updates, and resolution proof.
              </p>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {["ALL", "Pending", "In Progress", "Resolved"].map((st) => (
                <button
                  key={st}
                  onClick={() => setStatusFilter(st)}
                  className={`px-3 py-1 rounded-full text-xs font-semibold border transition-colors ${
                    statusFilter === st
                      ? "bg-navy-900 text-white border-navy-900"
                      : "bg-white text-slate-600 border-slate-300 hover:bg-slate-50"
                  }`}
                >
                  {st}
                </button>
              ))}
            </div>
          </div>

          {loadingList ? (
            <div className="bg-white rounded-2xl p-8 text-center text-sm text-slate-500 border border-slate-200">
              Loading your complaints...
            </div>
          ) : filteredComplaints.length === 0 ? (
            <div className="bg-white rounded-2xl p-8 text-center text-sm text-slate-500 border border-slate-200">
              No complaints found in this view. Submit your first report using the form!
            </div>
          ) : (
            filteredComplaints.map((c) => (
              <article
                key={c.id}
                className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 space-y-3"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs font-mono font-bold text-teal-700">
                        {c.complaint_code}
                      </span>
                      <StatusBadge status={c.status} />
                      <UrgencyBadge urgency={c.final_urgency} />
                      <LanguageBadge code={c.language_detected} />
                      <IntegrityBadge flag={c.integrity_flag} />
                    </div>
                    <h3 className="text-base font-bold text-navy-900 mt-1.5">{c.title}</h3>
                    <div className="text-xs text-slate-500 mt-0.5">
                      {c.ward} {c.street ? `· ${c.street}` : ""} · Submitted{" "}
                      {new Date(c.created_at).toLocaleString()}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-xs text-slate-500">Budget Priority</div>
                    <div className="text-lg font-extrabold text-navy-900">{c.priority_score}/100</div>
                  </div>
                </div>

                {/* Highlighted description showing urgency cues */}
                <p className="text-sm text-slate-700 leading-relaxed bg-slate-50 p-3 rounded-lg border border-slate-100">
                  <HighlightedText text={c.description} highlights={c.urgency_highlights} />
                </p>

                {/* AI Explanation & Multi-Dept Strip */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                  <div className="p-3 rounded-lg bg-navy-50/50 border border-navy-100 space-y-1">
                    <div className="font-semibold text-navy-900">Department Ownership</div>
                    <div>
                      Lead: <strong>{c.final_department}</strong> (
                      {Math.round(c.department_confidence * 100)}%)
                    </div>
                    {c.secondary_department && (
                      <div className="text-slate-600">
                        Supporting: <strong>{c.secondary_department}</strong>
                      </div>
                    )}
                    {c.bounce_risk && (
                      <div className="text-amber-700 font-medium">
                        Bounce-Risk Flagged: Lead accountability locked
                      </div>
                    )}
                  </div>
                  <div className="p-3 rounded-lg bg-amber-50/50 border border-amber-100 space-y-1">
                    <div className="font-semibold text-navy-900">Why {c.final_urgency} Urgency?</div>
                    <div className="text-slate-700">{c.urgency_reason}</div>
                    <div className="text-slate-500 inline-flex items-center gap-1 pt-0.5">
                      <GitMerge className="w-3.5 h-3.5 text-teal-600" />
                      Incident Group {c.duplicate_group_id} · {c.affected_reports_count} report
                      {c.affected_reports_count > 1 ? "s" : ""}
                    </div>
                  </div>
                </div>

                {/* Clarification box if flagged */}
                {(c.integrity_flag === "needs_clarification" ||
                  c.integrity_flag === "review_irrelevant") && (
                  <div className="p-3.5 rounded-xl bg-orange-50 border border-orange-200 space-y-2 text-xs">
                    <div className="font-semibold text-orange-900 flex items-center gap-1.5">
                      <Info className="w-4 h-4" />
                      {c.integrity_note}
                    </div>
                    <div className="flex gap-2">
                      <input
                        type="text"
                        value={clarifyInputs[c.id] || ""}
                        onChange={(e) =>
                          setClarifyInputs((s) => ({ ...s, [c.id]: e.target.value }))
                        }
                        placeholder="Add landmark, street, or extra details to help field workers..."
                        className="flex-1 px-3 py-1.5 rounded border border-orange-300 bg-white text-xs"
                      />
                      <button
                        type="button"
                        onClick={() => handleClarifySubmit(c.id)}
                        className="px-3 py-1.5 rounded bg-navy-900 text-white font-semibold"
                      >
                        Send Clarification
                      </button>
                    </div>
                    {clarifyStatus[c.id] && (
                      <div className="text-teal-800 font-medium">{clarifyStatus[c.id]}</div>
                    )}
                  </div>
                )}

                {/* Worker Resolution Notes & Photos */}
                {(c.worker_notes || c.image_url || c.completion_image_url) && (
                  <div className="p-3.5 rounded-xl bg-emerald-50/60 border border-emerald-200 space-y-2 text-xs">
                    {c.assigned_worker_name && (
                      <div>
                        Assigned Worker: <strong>{c.assigned_worker_name}</strong>
                      </div>
                    )}
                    {c.worker_notes && (
                      <div>
                        <strong>Resolution Notes:</strong> {c.worker_notes}
                      </div>
                    )}
                    <div className="flex flex-wrap gap-4 pt-1">
                      {c.image_url && (
                        <div>
                          <div className="text-[11px] font-semibold text-slate-600 mb-1">
                            Citizen Submitted Photo
                          </div>
                          <img
                            src={c.image_url}
                            alt="Citizen evidence"
                            className="h-24 w-36 object-cover rounded-lg border border-slate-200"
                          />
                        </div>
                      )}
                      {c.completion_image_url && (
                        <div>
                          <div className="text-[11px] font-semibold text-emerald-700 mb-1">
                            Worker Completion Proof
                          </div>
                          <img
                            src={c.completion_image_url}
                            alt="Completion proof"
                            className="h-24 w-36 object-cover rounded-lg border border-emerald-300"
                          />
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {/* Timeline */}
                {c.history && c.history.length > 0 && (
                  <div className="pt-2 border-t border-slate-100">
                    <div className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5" /> Status Timeline
                    </div>
                    <div className="space-y-1.5">
                      {c.history.map((h) => (
                        <div key={h.id} className="text-xs flex items-start gap-2 text-slate-600">
                          <span className="w-1.5 h-1.5 rounded-full bg-teal-500 mt-1.5 shrink-0" />
                          <div>
                            <span className="font-semibold text-navy-900">{h.action}</span>:{" "}
                            {h.details}{" "}
                            <span className="text-slate-400">
                              ({new Date(h.created_at).toLocaleString()})
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </article>
            ))
          )}
        </section>
      </div>
    </PortalLayout>
  );
}
