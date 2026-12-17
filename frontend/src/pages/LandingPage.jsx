import React from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Brain,
  CheckCircle2,
  Coins,
  ExternalLink,
  FileSearch,
  GitMerge,
  Globe2,
  MapPin,
  PhoneCall,
  ShieldAlert,
  Users,
} from "lucide-react";
import { Navbar } from "../components/Navbar";
import { Footer } from "../components/Footer";
import { useAuth } from "../hooks/useAuth";

const FEATURES = [
  {
    icon: Brain,
    title: "6-Department AI Routing",
    desc: "Classifies Water Supply, Roads, Electricity, Sanitation, Public Health & Safety with confidence scores.",
  },
  {
    icon: ShieldAlert,
    title: "Explainable Urgency Detection",
    desc: "Assigns Low to Emergency with plain-English reasons and highlights the exact trigger phrases in the text.",
  },
  {
    icon: GitMerge,
    title: "Duplicate Incident Clustering",
    desc: "Groups similar area complaints into one incident while preserving every individual citizen's submission.",
  },
  {
    icon: Globe2,
    title: "Multilingual & Code-Mixed",
    desc: "Supports Tamil, English, Hindi, Telugu & Tanglish without penalizing spelling errors or mixed writing.",
  },
  {
    icon: Coins,
    title: "Complaint-to-Budget Engine",
    desc: "Calculates an explainable 0–100 priority score with cost-effectiveness breakdowns and admin override logs.",
  },
  {
    icon: Users,
    title: "Multi-Department & Audit",
    desc: "Tracks Lead + Supporting departments with bounce-risk flags and synthetic fairness review indicators.",
  },
];

const STEPS = [
  {
    step: "01",
    title: "Citizen Reports",
    desc: "Submit issues by text, voice input, or photo in Tamil, English, or Tanglish across any municipal ward.",
  },
  {
    step: "02",
    title: "Explainable AI Triage",
    desc: "Engine detects language, routes primary + supporting departments, highlights urgency cues, and checks duplicates.",
  },
  {
    step: "03",
    title: "Admin Review & Dispatch",
    desc: "Administrators view priority scores, map clusters, override AI with written reasons, and assign field workers.",
  },
  {
    step: "04",
    title: "Verified Resolution",
    desc: "Workers update status to Resolved with completion photo proof; citizens track every step live.",
  },
];

export function LandingPage() {
  const { user } = useAuth();
  const portalPath =
    user?.role === "admin" ? "/admin" : user?.role === "worker" ? "/worker" : "/citizen";

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />

      {/* Hero Section */}
      <section className="bg-gradient-to-br from-navy-950 via-navy-900 to-navy-800 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-20 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-7 space-y-5">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-teal-500/15 border border-teal-400/30 text-teal-300 text-xs font-semibold">
              HackNorth Polar Edition · Team WHO CARES · Track 1.3
            </div>
            <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight">
              Makkal Voice 2.0
            </h1>
            <p className="text-lg sm:text-xl text-teal-300 font-medium">
              Every Voice Matters. Every Problem Deserves Action.
            </p>
            <p className="text-slate-300 text-sm sm:text-base max-w-2xl leading-relaxed">
              An explainable AI-powered citizen grievance triage platform connecting citizens,
              government field workers, and municipal administrators—turning multilingual petitions
              into transparent, prioritized, and accountable civic action.
            </p>

            <div className="flex flex-wrap gap-3 pt-2">
              {user ? (
                <Link
                  to={portalPath}
                  className="inline-flex items-center gap-2 px-5 py-3 rounded-lg bg-teal-500 hover:bg-teal-400 text-navy-950 font-bold text-sm transition-colors"
                >
                  Open {user.role.charAt(0).toUpperCase() + user.role.slice(1)} Portal
                  <ArrowRight className="w-4 h-4" />
                </Link>
              ) : (
                <>
                  <Link
                    to="/auth?mode=register"
                    className="inline-flex items-center gap-2 px-5 py-3 rounded-lg bg-teal-500 hover:bg-teal-400 text-navy-950 font-bold text-sm transition-colors"
                  >
                    Citizen Registration
                    <ArrowRight className="w-4 h-4" />
                  </Link>
                  <Link
                    to="/auth?mode=login"
                    className="inline-flex items-center gap-2 px-5 py-3 rounded-lg bg-white/10 hover:bg-white/20 text-white font-semibold text-sm border border-white/20 transition-colors"
                  >
                    Portal Login (Citizen / Worker / Admin)
                  </Link>
                </>
              )}
            </div>
          </div>

          <div className="lg:col-span-5">
            <div className="bg-white/5 border border-white/10 rounded-2xl p-6 space-y-4 backdrop-blur-sm">
              <div className="text-xs font-semibold uppercase tracking-wider text-teal-300">
                Live End-to-End Triage Pipeline
              </div>
              <div className="space-y-3 text-sm">
                <div className="p-3 rounded-lg bg-navy-950/60 border border-white/10">
                  <div className="text-xs text-slate-400">Sample Multilingual Input</div>
                  <div className="text-white font-medium mt-0.5">
                    "Water pipe leak aagi road full-a damage aaguthu in Adyar"
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-2.5 text-xs">
                  <div className="p-3 rounded-lg bg-teal-500/10 border border-teal-400/20">
                    <div className="text-teal-300 font-semibold">Lead Department</div>
                    <div className="text-white font-bold mt-0.5">Water Supply</div>
                    <div className="text-slate-300 mt-0.5">Supporting: Roads</div>
                  </div>
                  <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-400/20">
                    <div className="text-amber-300 font-semibold">Explainable Urgency</div>
                    <div className="text-white font-bold mt-0.5">High Priority</div>
                    <div className="text-slate-300 mt-0.5">Cues: pipe leak, damage</div>
                  </div>
                </div>
                <div className="flex items-center justify-between text-xs text-slate-300 pt-1">
                  <span className="inline-flex items-center gap-1">
                    <CheckCircle2 className="w-3.5 h-3.5 text-teal-400" />
                    Duplicate Cluster Preserved
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <FileSearch className="w-3.5 h-3.5 text-teal-400" />
                    Explainable Score / 100
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <h2 className="text-2xl sm:text-3xl font-bold text-navy-900">How Makkal Voice 2.0 Works</h2>
          <p className="text-slate-600 text-sm mt-2">
            Built for transparent civic governance—AI assists triage with clear reasons while human
            officials retain full accountability.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {STEPS.map((s) => (
            <div
              key={s.step}
              className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm flex flex-col"
            >
              <span className="text-xs font-extrabold text-teal-600 tracking-wider">STEP {s.step}</span>
              <h3 className="font-bold text-navy-900 text-base mt-1.5">{s.title}</h3>
              <p className="text-xs text-slate-600 mt-2 leading-relaxed">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Key Features */}
      <section className="bg-white border-y border-slate-200 py-14">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between mb-8 gap-3">
            <div>
              <h2 className="text-2xl sm:text-3xl font-bold text-navy-900">Core Civic AI Capabilities</h2>
              <p className="text-slate-600 text-sm mt-1">
                Every prediction is inspectable, fair across languages, and auditable.
              </p>
            </div>
            <Link
              to="/auth?mode=login"
              className="text-sm font-semibold text-teal-700 hover:text-teal-600 inline-flex items-center gap-1"
            >
              Try Live Demo Portals <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {FEATURES.map((f) => {
              const Icon = f.icon;
              return (
                <div
                  key={f.title}
                  className="p-5 rounded-xl border border-slate-200 bg-slate-50/70 hover:border-teal-300 transition-colors"
                >
                  <div className="w-10 h-10 rounded-lg bg-navy-900 text-teal-400 flex items-center justify-center mb-3">
                    <Icon className="w-5 h-5" />
                  </div>
                  <h3 className="font-bold text-navy-900 text-base">{f.title}</h3>
                  <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">{f.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Tamil Nadu CM Helpline External Reference */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 w-full">
        <div className="bg-navy-900 text-white rounded-2xl p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-1.5">
            <div className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-teal-300">
              <MapPin className="w-3.5 h-3.5" />
              External Government Service
            </div>
            <h3 className="text-xl font-bold">Tamil Nadu CM Helpline: 1100</h3>
            <p className="text-xs sm:text-sm text-slate-300 max-w-2xl">
              Need direct escalation to the official state portal? Makkal Voice 2.0 links here for
              citizen convenience—this is an external government service, not a direct API integration.
            </p>
          </div>
          <a
            href="https://cmhelpline.tnega.org/portal/en/home"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-teal-500 hover:bg-teal-400 text-navy-950 font-bold text-sm shrink-0 transition-colors"
          >
            <PhoneCall className="w-4 h-4" />
            Visit CM Helpline (1100)
            <ExternalLink className="w-4 h-4" />
          </a>
        </div>
      </section>

      <Footer />
    </div>
  );
}
