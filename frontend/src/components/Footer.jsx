import React from "react";
import { ExternalLink, PhoneCall } from "lucide-react";

export function Footer() {
  return (
    <footer className="bg-navy-950 text-slate-300 border-t border-navy-800 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 grid grid-cols-1 md:grid-cols-3 gap-6 text-sm">
        <div>
          <div className="font-bold text-white text-base">Makkal Voice 2.0</div>
          <p className="text-slate-400 mt-1 text-xs leading-relaxed">
            Every Voice Matters. Every Problem Deserves Action. Built by Team WHO CARES for
            HackNorth Polar Edition — Track 1.3 (Petition Triage Engine for Citizen Grievances).
          </p>
        </div>

        <div>
          <div className="font-semibold text-white mb-2">Tamil Nadu CM Helpline (External)</div>
          <p className="text-xs text-slate-400 mb-2">
            Official state government helpline — presented as an external service, not a direct API integration.
          </p>
          <a
            href="https://cmhelpline.tnega.org/portal/en/home"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 px-3 py-1.5 rounded bg-navy-800 hover:bg-navy-700 text-teal-300 text-xs font-medium border border-navy-700"
          >
            <PhoneCall className="w-3.5 h-3.5" />
            Call 1100 · Visit CM Helpline Portal
            <ExternalLink className="w-3 h-3" />
          </a>
        </div>

        <div>
          <div className="font-semibold text-white mb-2">Project & Contact</div>
          <ul className="text-xs text-slate-400 space-y-1">
            <li>Team: WHO CARES</li>
            <li>Support Email: support@makkalvoice-demo.org</li>
            <li>Civic Data Disclaimer: Synthetic demo estimates & non-PII sample records.</li>
          </ul>
        </div>
      </div>
    </footer>
  );
}
