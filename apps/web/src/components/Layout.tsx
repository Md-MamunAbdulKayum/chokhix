// App shell: a fixed sidebar with primary navigation plus a scrollable content
// region where the routed page renders.
import type { ReactNode } from "react";
import { NavLink, Outlet } from "react-router-dom";

const NAV: { to: string; label: string; end: boolean; icon: ReactNode }[] = [
  { to: "/", label: "Overview", end: true, icon: <GridIcon /> },
  { to: "/requests", label: "Requests", end: false, icon: <ListIcon /> },
  { to: "/playground", label: "Playground", end: false, icon: <SendIcon /> },
  { to: "/settings", label: "Settings", end: false, icon: <SlidersIcon /> },
];

export default function Layout() {
  return (
    <div className="flex min-h-screen">
      <aside className="relative flex w-60 flex-col bg-ink text-slate-100">
        <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-blue-400 to-violet-400" />
        <div className="flex items-center gap-3 px-4 pb-4 pt-6">
          <img
            src="/logo.png"
            alt=""
            width={62}
            height={36}
            className="h-9 w-auto shrink-0"
          />
          <div className="min-w-0">
            <div className="text-lg font-semibold leading-none tracking-tight">Chokhix</div>
            <div className="mt-1 text-[11px] font-medium uppercase tracking-[0.14em] text-slate-400">
              Auth testing
            </div>
          </div>
        </div>
        <nav className="mt-2 flex-1 space-y-1 px-3">
          {NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-white/10 text-white shadow-[inset_2px_0_0_#60a5fa]"
                    : "text-slate-300 hover:bg-white/5 hover:text-white"
                }`
              }
            >
              <span className="text-slate-300">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="px-5 py-4 text-xs text-slate-500">v0.1.0</div>
      </aside>

      <main className="flex-1 overflow-y-auto">
        <div className="mx-auto max-w-6xl px-6 py-8">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

function GridIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="1.75">
      <rect x="3.5" y="3.5" width="7" height="7" rx="1.5" />
      <rect x="13.5" y="3.5" width="7" height="7" rx="1.5" />
      <rect x="3.5" y="13.5" width="7" height="7" rx="1.5" />
      <rect x="13.5" y="13.5" width="7" height="7" rx="1.5" />
    </svg>
  );
}

function ListIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="1.75">
      <path d="M8 6h12M8 12h12M8 18h12" strokeLinecap="round" />
      <path d="M4 6h.01M4 12h.01M4 18h.01" strokeLinecap="round" />
    </svg>
  );
}

function SendIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="1.75">
      <path d="M4 12h10" strokeLinecap="round" />
      <path d="M12 6l6 6-6 6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function SlidersIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="1.75">
      <path d="M4 7h16M4 17h16" strokeLinecap="round" />
      <circle cx="9" cy="7" r="2.25" />
      <circle cx="15" cy="17" r="2.25" />
    </svg>
  );
}
