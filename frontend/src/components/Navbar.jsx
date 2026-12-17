import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { LogOut, PhoneCall, ShieldCheck, UserCircle2, Menu, X } from "lucide-react";
import { useAuth } from "../hooks/useAuth";

export function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = React.useState(false);

  const portalPath =
    user?.role === "admin"
      ? "/admin"
      : user?.role === "worker"
      ? "/worker"
      : "/citizen";

  function handleLogout() {
    logout();
    navigate("/");
  }

  return (
    <header className="bg-navy-900 text-white border-b border-navy-800 sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-teal-500 flex items-center justify-center font-extrabold text-navy-950 text-sm shadow-sm">
            MV
          </div>
          <div>
            <div className="font-bold text-base tracking-tight leading-tight flex items-center gap-2">
              Makkal Voice 2.0
              <span className="hidden sm:inline-block text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded bg-teal-500/20 text-teal-300 border border-teal-500/30">
                Track 1.3
              </span>
            </div>
            <div className="text-[11px] text-slate-300 hidden sm:block">
              Every Voice Matters. Every Problem Deserves Action.
            </div>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-5 text-sm">
          <Link to="/" className="text-slate-200 hover:text-white transition-colors">
            Home
          </Link>
          <a
            href="https://cmhelpline.tnega.org/portal/en/home"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-teal-300 hover:text-teal-200 transition-colors"
            title="External Tamil Nadu Government Service"
          >
            <PhoneCall className="w-3.5 h-3.5" />
            TN CM Helpline: 1100
          </a>

          {user ? (
            <>
              <Link
                to={portalPath}
                className="px-3 py-1.5 rounded-md bg-teal-600 hover:bg-teal-500 font-medium text-white transition-colors flex items-center gap-1.5"
              >
                <ShieldCheck className="w-4 h-4" />
                {user.role === "admin"
                  ? "Admin Portal"
                  : user.role === "worker"
                  ? "Worker Portal"
                  : "Citizen Portal"}
              </Link>
              <div className="flex items-center gap-2 pl-2 border-l border-navy-700">
                <UserCircle2 className="w-4 h-4 text-slate-300" />
                <span className="text-xs text-slate-200 max-w-[140px] truncate">{user.name}</span>
                <button
                  onClick={handleLogout}
                  className="p-1.5 rounded hover:bg-navy-800 text-slate-300 hover:text-white transition-colors"
                  title="Sign out"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            </>
          ) : (
            <div className="flex items-center gap-2">
              <Link
                to="/auth?mode=login"
                className="px-3.5 py-1.5 rounded-md border border-slate-600 hover:border-slate-400 text-slate-100 font-medium transition-colors"
              >
                Login
              </Link>
              <Link
                to="/auth?mode=register"
                className="px-3.5 py-1.5 rounded-md bg-teal-600 hover:bg-teal-500 text-white font-medium transition-colors"
              >
                Register
              </Link>
            </div>
          )}
        </nav>

        <button
          onClick={() => setMenuOpen((v) => !v)}
          className="md:hidden p-2 rounded-md hover:bg-navy-800"
          aria-label="Toggle Menu"
        >
          {menuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {menuOpen && (
        <div className="md:hidden border-t border-navy-800 bg-navy-900 px-4 py-3 space-y-2 text-sm">
          <Link to="/" onClick={() => setMenuOpen(false)} className="block py-1.5 text-slate-200">
            Home
          </Link>
          <a
            href="https://cmhelpline.tnega.org/portal/en/home"
            target="_blank"
            rel="noopener noreferrer"
            className="block py-1.5 text-teal-300"
          >
            TN CM Helpline: 1100 (External)
          </a>
          {user ? (
            <>
              <Link
                to={portalPath}
                onClick={() => setMenuOpen(false)}
                className="block py-1.5 font-semibold text-teal-300"
              >
                Go to {user.role.toUpperCase()} Portal
              </Link>
              <button onClick={handleLogout} className="block py-1.5 text-red-300">
                Sign Out ({user.name})
              </button>
            </>
          ) : (
            <div className="flex gap-2 pt-1">
              <Link
                to="/auth?mode=login"
                onClick={() => setMenuOpen(false)}
                className="px-3 py-1.5 rounded border border-slate-600 text-white"
              >
                Login
              </Link>
              <Link
                to="/auth?mode=register"
                onClick={() => setMenuOpen(false)}
                className="px-3 py-1.5 rounded bg-teal-600 text-white"
              >
                Register
              </Link>
            </div>
          )}
        </div>
      )}
    </header>
  );
}
