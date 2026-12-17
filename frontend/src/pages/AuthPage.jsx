import React, { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { KeyRound, ShieldCheck, UserPlus, AlertCircle } from "lucide-react";
import { Navbar } from "../components/Navbar";
import { Footer } from "../components/Footer";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";

const DEMO_ACCOUNTS = [
  {
    label: "Citizen Demo",
    role: "citizen",
    email: "citizen@makkalvoice.in",
    pass: "Citizen@123",
    desc: "Submit & track complaints",
  },
  {
    label: "Worker Demo (Water)",
    role: "worker",
    email: "worker.water@makkalvoice.gov",
    pass: "Worker@123",
    desc: "Update assigned field tasks",
  },
  {
    label: "Worker Demo (Roads)",
    role: "worker",
    email: "worker.roads@makkalvoice.gov",
    pass: "Worker@123",
    desc: "Update assigned road tasks",
  },
  {
    label: "Administrator Demo",
    role: "admin",
    email: "admin@makkalvoice.gov",
    pass: "Admin@123",
    desc: "Triage, assign, budget & audit",
  },
];

export function AuthPage() {
  const [params] = useSearchParams();
  const initialMode = params.get("mode") === "register" ? "register" : "login";
  const [mode, setMode] = useState(initialMode);
  const [wards, setWards] = useState([]);

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [ward, setWard] = useState("Ward 1 - Adyar North");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const { login, register } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    setMode(params.get("mode") === "register" ? "register" : "login");
  }, [params]);

  useEffect(() => {
    api
      .getMeta()
      .then((d) => setWards(d.wards || []))
      .catch(() => {});
  }, []);

  function redirectByRole(role) {
    if (role === "admin") navigate("/admin");
    else if (role === "worker") navigate("/worker");
    else navigate("/citizen");
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      let user;
      if (mode === "register") {
        user = await register({ name, email, password, ward });
      } else {
        user = await login(email, password);
      }
      redirectByRole(user.role);
    } catch (err) {
      setError(err.message || "Authentication failed.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDemoLogin(acc) {
    setError("");
    setMode("login");
    setEmail(acc.email);
    setPassword(acc.pass);
    setSubmitting(true);
    try {
      const user = await login(acc.email, acc.pass);
      redirectByRole(user.role);
    } catch (err) {
      setError(err.message || "Demo login failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />
      <main className="flex-1 max-w-5xl w-full mx-auto px-4 py-10 grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Auth Card */}
        <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8">
          <div className="flex gap-2 p-1 rounded-lg bg-slate-100 mb-6">
            <button
              type="button"
              onClick={() => {
                setMode("login");
                setError("");
              }}
              className={`flex-1 py-2 text-sm font-semibold rounded-md flex items-center justify-center gap-1.5 transition-colors ${
                mode === "login" ? "bg-navy-900 text-white shadow-sm" : "text-slate-600 hover:text-navy-900"
              }`}
            >
              <KeyRound className="w-4 h-4" />
              Portal Login
            </button>
            <button
              type="button"
              onClick={() => {
                setMode("register");
                setError("");
              }}
              className={`flex-1 py-2 text-sm font-semibold rounded-md flex items-center justify-center gap-1.5 transition-colors ${
                mode === "register" ? "bg-teal-600 text-white shadow-sm" : "text-slate-600 hover:text-navy-900"
              }`}
            >
              <UserPlus className="w-4 h-4" />
              Citizen Registration
            </button>
          </div>

          <h1 className="text-xl font-bold text-navy-900">
            {mode === "login" ? "Sign in to Makkal Voice 2.0" : "Create a Citizen Account"}
          </h1>
          <p className="text-xs text-slate-500 mt-1 mb-5">
            {mode === "login"
              ? "Role-based authentication routes you automatically to your Citizen, Worker, or Admin workspace."
              : "Register to submit grievances, track live resolution evidence, and clarify flagged reports."}
          </p>

          {error && (
            <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs flex items-start gap-2">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === "register" && (
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Karthikeyan M"
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-500"
                />
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Email Address</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@example.com"
                className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-500"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Password</label>
              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Minimum 6 characters"
                className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-500"
              />
            </div>

            {mode === "register" && (
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Default Ward / Area</label>
                <select
                  value={ward}
                  onChange={(e) => setWard(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-teal-500"
                >
                  {(wards.length > 0
                    ? wards
                    : [{ ward: "Ward 1 - Adyar North" }, { ward: "Ward 2 - Anna Nagar West" }]
                  ).map((w) => (
                    <option key={w.ward} value={w.ward}>
                      {w.ward}
                    </option>
                  ))}
                </select>
              </div>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full py-2.5 rounded-lg bg-navy-900 hover:bg-navy-800 disabled:opacity-60 text-white font-semibold text-sm transition-colors"
            >
              {submitting
                ? "Please wait..."
                : mode === "login"
                ? "Sign In"
                : "Register Citizen Account"}
            </button>
          </form>
        </div>

        {/* One-Click Demo Accounts */}
        <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 shadow-sm p-6">
          <div className="flex items-center gap-2 text-navy-900 font-bold text-sm mb-1">
            <ShieldCheck className="w-4 h-4 text-teal-600" />
            Hackathon Quick-Login Accounts
          </div>
          <p className="text-xs text-slate-500 mb-4">
            Click any role below to sign in immediately and test the end-to-end complaint lifecycle.
          </p>

          <div className="space-y-2.5">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                disabled={submitting}
                onClick={() => handleDemoLogin(acc)}
                className="w-full text-left p-3.5 rounded-xl border border-slate-200 hover:border-teal-500 hover:bg-teal-50/40 transition-colors"
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-navy-900 text-sm">{acc.label}</span>
                  <span className="text-[11px] font-semibold uppercase px-2 py-0.5 rounded bg-navy-50 text-navy-800">
                    {acc.role}
                  </span>
                </div>
                <div className="text-xs text-slate-600 mt-0.5">{acc.desc}</div>
                <div className="text-[11px] text-slate-400 mt-1 font-mono">{acc.email}</div>
              </button>
            ))}
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}
