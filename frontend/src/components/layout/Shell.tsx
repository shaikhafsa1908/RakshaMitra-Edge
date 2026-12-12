import { useEffect, useRef, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import clsx from "clsx";
import { MotionConfig, motion } from "framer-motion";
import {
  BellRing, BookOpen, Bot, ChevronsLeft, ChevronsRight, FileAudio, Image as ImageIcon, LayoutDashboard, Link2, Lock, Menu,
  MessageSquareWarning, Moon, Plus, Radar, ScrollText, Settings, ShieldCheck, Sun, X,
} from "lucide-react";
import { api } from "../../lib/api";
import { timeAgo } from "../../lib/format";
import { useApp } from "../../lib/store";
import { useAsync } from "../../lib/useAsync";
import { RiskBadge } from "../ui/ui";
import { Toaster } from "../ui/Toaster";

export const NAV = [
  { to: "/", label: "Overview", icon: LayoutDashboard, end: true },
  { to: "/message", label: "Message Guardian", icon: MessageSquareWarning },
  { to: "/link", label: "Link Scanner", icon: Link2 },
  { to: "/screenshot", label: "Screenshot Analyzer", icon: ImageIcon },
  { to: "/voice", label: "Voice Analyzer", icon: FileAudio },
  { to: "/assistant", label: "AI Safety Assistant", icon: Bot },
  { to: "/threats", label: "Threat Intelligence", icon: Radar },
  { to: "/history", label: "Analysis History", icon: ScrollText },
  { to: "/learn", label: "Learn & Protect", icon: BookOpen },
  { to: "/privacy", label: "Privacy Center", icon: Lock },
  { to: "/settings", label: "Settings", icon: Settings },
];

function Brand({ collapsed }: { collapsed?: boolean }) {
  return (
    <div className="flex items-center gap-3 px-2">
      <img src="/favicon.svg" alt="" className="h-9 w-9 shrink-0" />
      {!collapsed && <div className="leading-tight"><div className="font-bold tracking-tight">RakshaMitra <span className="grad-text">Edge</span></div><div className="text-[11px] text-muted">Your Digital Safety. Powered by Private AI.</div></div>}
    </div>
  );
}

function NavList({ collapsed, onNavigate }: { collapsed?: boolean; onNavigate?: () => void }) {
  return (
    <nav aria-label="Main" className="mt-6 flex-1 space-y-1 overflow-y-auto">
      {NAV.map(({ to, label, icon: I, end }) => (
        <NavLink key={to} to={to} end={end} onClick={onNavigate} title={collapsed ? label : undefined}
          className={({ isActive }) => clsx("flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition",
            isActive ? "bg-brand/15 text-ink shadow-glow" : "text-muted hover:bg-surface2 hover:text-ink", collapsed && "justify-center")}>
          <I className="h-5 w-5 shrink-0" aria-hidden />{!collapsed ? label : <span className="sr-only">{label}</span>}
        </NavLink>
      ))}
    </nav>
  );
}

function QuickActions() {
  const [open, setOpen] = useState(false); const nav = useNavigate(); const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const close = (e: MouseEvent) => { if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false); };
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    document.addEventListener("mousedown", close); document.addEventListener("keydown", esc);
    return () => { document.removeEventListener("mousedown", close); document.removeEventListener("keydown", esc); };
  }, []);
  const items = [["/message", "Check a message", MessageSquareWarning], ["/link", "Scan a link", Link2], ["/screenshot", "Analyze a screenshot", ImageIcon], ["/voice", "Analyze a voice recording", FileAudio]] as const;
  return (
    <div className="relative" ref={ref}>
      <button onClick={() => setOpen(!open)} aria-haspopup="menu" aria-expanded={open}
        className="btn-grad inline-flex items-center gap-2 rounded-xl px-3 py-2 text-sm font-semibold text-white shadow-glow"><Plus className="h-4 w-4" aria-hidden /><span className="hidden sm:inline">New analysis</span><span className="sr-only sm:hidden">New analysis</span></button>
      {open && (
        <div role="menu" className="glass absolute right-0 z-40 mt-2 w-60 rounded-xl border border-line bg-surface p-1.5 shadow-soft">
          {items.map(([to, label, I]) => (
            <button key={to} role="menuitem" onClick={() => { setOpen(false); nav(to); }} className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm hover:bg-surface2"><I className="h-4 w-4 text-brand" aria-hidden />{label}</button>
          ))}
        </div>
      )}
    </div>
  );
}

function Notifications() {
  const [open, setOpen] = useState(false); const nav = useNavigate(); const ref = useRef<HTMLDivElement>(null);
  const { data, reload } = useAsync(() => api.stats(false), []);
  useEffect(() => {
    const close = (e: MouseEvent) => { if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false); };
    document.addEventListener("mousedown", close); return () => document.removeEventListener("mousedown", close);
  }, []);
  const alerts = data?.recent_high_risk ?? [];
  return (
    <div className="relative" ref={ref}>
      <button onClick={() => { setOpen(!open); if (!open) void reload(); }} aria-label={`Notifications, ${alerts.length} high-risk alerts`} aria-expanded={open}
        className="relative rounded-xl p-2 text-muted hover:bg-surface2 hover:text-ink"><BellRing className="h-5 w-5" aria-hidden />
        {alerts.length > 0 && <span className="absolute right-1 top-1 h-2.5 w-2.5 rounded-full bg-danger" />}</button>
      {open && (
        <div className="glass absolute right-0 z-40 mt-2 w-80 max-w-[92vw] rounded-xl border border-line bg-surface p-2 shadow-soft">
          <p className="px-2 py-1 text-xs font-semibold uppercase tracking-wide text-muted">Recent high-risk analyses</p>
          {alerts.length === 0 ? <p className="px-2 py-4 text-sm text-muted">No high-risk analyses yet.</p> : alerts.slice(0, 5).map((a) => (
            <button key={a.id} onClick={() => { setOpen(false); nav(`/history?open=${a.id}`); }} className="flex w-full flex-col gap-1 rounded-lg px-2 py-2 text-left hover:bg-surface2">
              <span className="flex items-center justify-between"><RiskBadge level={a.risk_level} score={a.risk_score} /><span className="text-xs text-muted">{timeAgo(a.created_at)}</span></span>
              <span className="truncate text-sm">{a.content_preview}</span></button>))}
        </div>
      )}
    </div>
  );
}

export function Shell() {
  const [collapsed, setCollapsed] = useState(false); const [mobile, setMobile] = useState(false);
  const { theme, setTheme } = useApp(); const loc = useLocation();
  useEffect(() => { setMobile(false); window.scrollTo?.(0, 0); }, [loc.pathname]);
  return (
    <div className="flex min-h-full">
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-2 focus:top-2 focus:z-[70] focus:rounded-lg focus:bg-surface focus:px-3 focus:py-2">Skip to content</a>
      <aside className={clsx("glass sticky top-0 hidden h-screen shrink-0 flex-col border-r border-line p-3 transition-[width] md:flex", collapsed ? "w-[4.5rem]" : "w-64")}>
        <Brand collapsed={collapsed} /><NavList collapsed={collapsed} />
        <button onClick={() => setCollapsed(!collapsed)} aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          className="mt-2 flex items-center justify-center gap-2 rounded-xl p-2 text-sm text-muted hover:bg-surface2 hover:text-ink">
          {collapsed ? <ChevronsRight className="h-5 w-5" aria-hidden /> : <><ChevronsLeft className="h-5 w-5" aria-hidden />Collapse</>}</button>
      </aside>

      {mobile && (
        <div className="fixed inset-0 z-50 md:hidden" role="dialog" aria-modal="true" aria-label="Navigation menu">
          <div className="absolute inset-0 bg-black/60" onClick={() => setMobile(false)} />
          <div className="glass absolute inset-y-0 left-0 flex w-72 max-w-[85vw] flex-col border-r border-line bg-surface p-3">
            <div className="flex items-center justify-between"><Brand /><button onClick={() => setMobile(false)} aria-label="Close menu" className="rounded-lg p-2 text-muted"><X className="h-5 w-5" /></button></div>
            <NavList onNavigate={() => setMobile(false)} />
          </div>
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="glass sticky top-0 z-30 flex items-center gap-2 border-b border-line px-3 py-2.5 md:px-6">
          <button onClick={() => setMobile(true)} aria-label="Open menu" className="rounded-xl p-2 text-muted hover:bg-surface2 md:hidden"><Menu className="h-5 w-5" /></button>
          <div className="flex items-center gap-2 md:hidden"><ShieldCheck className="h-5 w-5 text-brand" aria-hidden /><span className="font-semibold">RakshaMitra</span></div>
          <div className="ml-auto flex items-center gap-1.5">
            <QuickActions />
            <Notifications />
            <button onClick={() => setTheme(theme === "dark" ? "light" : "dark")} aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
              className="rounded-xl p-2 text-muted hover:bg-surface2 hover:text-ink">{theme === "dark" ? <Sun className="h-5 w-5" aria-hidden /> : <Moon className="h-5 w-5" aria-hidden />}</button>
          </div>
        </header>
        <main id="main" tabIndex={-1} className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 md:px-8 md:py-8">
          <MotionConfig reducedMotion="user"><motion.div key={loc.pathname} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.18 }}><Outlet /></motion.div></MotionConfig>
        </main>
        <footer className="px-4 pb-6 text-center text-xs text-muted">RakshaMitra Edge · Project owner: HAFSA SHAIK · A heuristic screening aid, not a guarantee of fraud detection.</footer>
      </div>
      <Toaster />
    </div>
  );
}
