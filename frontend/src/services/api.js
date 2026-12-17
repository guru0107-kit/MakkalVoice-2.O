const API_BASE = import.meta.env.VITE_API_BASE || "";

export function getToken() {
  return localStorage.getItem("mv_token");
}

export function setAuthStorage(token, user) {
  localStorage.setItem("mv_token", token);
  localStorage.setItem("mv_user", JSON.stringify(user));
}

export function clearAuthStorage() {
  localStorage.removeItem("mv_token");
  localStorage.removeItem("mv_user");
}

export function getStoredUser() {
  try {
    const raw = localStorage.getItem("mv_user");
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}) };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  let data = null;
  const contentType = res.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await res.json();
  } else {
    data = await res.text();
  }

  if (!res.ok) {
    let msg =
      (data && typeof data === "object" && (data.detail || data.message)) ||
      (typeof data === "string" && data.trim()) ||
      `Request failed (${res.status})`;
    if (res.status === 500 && (!data || (typeof data === "string" && !data.includes("detail")))) {
      msg =
        "Cannot reach the FastAPI backend on http://127.0.0.1:8000 (HTTP 500 proxy error). Please start the backend server and try again.";
    }
    throw new Error(msg);
  }
  return data;
}

export const api = {
  // Meta
  getMeta: () => request("/api/meta/wards"),

  // Auth
  login: (email, password) =>
    request("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  register: (payload) =>
    request("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  me: () => request("/api/auth/me"),

  // Citizen
  analyzePreview: (payload) =>
    request("/api/complaints/analyze", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  submitComplaint: (formData) =>
    request("/api/complaints", {
      method: "POST",
      body: formData,
    }),
  getMyComplaints: () => request("/api/complaints/my"),
  getComplaintDetail: (id) => request(`/api/complaints/${id}`),
  clarifyComplaint: (id, clarification_text) =>
    request(`/api/complaints/${id}/clarify`, {
      method: "POST",
      body: JSON.stringify({ clarification_text }),
    }),

  // Worker
  getWorkerComplaints: () => request("/api/worker/complaints"),
  updateWorkerComplaint: (id, formData) =>
    request(`/api/worker/complaints/${id}`, {
      method: "PATCH",
      body: formData,
    }),

  // Admin
  getAdminDashboard: () => request("/api/admin/dashboard"),
  getModelMetrics: () => request("/api/admin/model-metrics"),
  assignComplaint: (id, worker_id, admin_instructions) =>
    request(`/api/admin/complaints/${id}/assign`, {
      method: "POST",
      body: JSON.stringify({ worker_id, admin_instructions }),
    }),
  overrideComplaint: (id, payload) =>
    request(`/api/admin/complaints/${id}/override`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
