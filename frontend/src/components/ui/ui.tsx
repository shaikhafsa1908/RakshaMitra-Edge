import { forwardRef, useEffect, useId, useRef, type ButtonHTMLAttributes, type HTMLAttributes, type ReactNode } from "react";
import clsx from "clsx";
import { AlertTriangle, CheckCircle2, Info, Loader2, ShieldAlert, ShieldCheck, ShieldQuestion, X } from "lucide-react";
import type { RiskLevel } from "../../lib/types";
import { levelLabel } from "../../lib/format";

/* ---------- Button ---------- */
type BtnProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "ghost" | "danger"; size?: "sm" | "md"; loading?: boolean };
export const Button = forwardRef<HTMLButtonElement, BtnProps>(function Button(
  { variant = "primary", size = "md", loading, disabled, className, children, ...rest }, ref) {
  return (
    <button ref={ref} disabled={disabled || loading} aria-busy={loading || undefined}
      className={clsx("inline-flex items-center justify-center gap-2 rounded-xl font-semibold transition select-none disabled:opacity-50 disabled:cursor-not-allowed",
        size === "sm" ? "px-3 py-1.5 text-sm" : "px-4 py-2.5 text-sm",
        variant === "primary" && "btn-grad text-white shadow-glow hover:brightness-110 active:brightness-95",
        variant === "secondary" && "bg-surface2 text-ink border border-line hover:border-brand/60",
        variant === "ghost" && "text-muted hover:text-ink hover:bg-surface2",
        variant === "danger" && "bg-danger/10 text-danger border border-danger/40 hover:bg-danger/20", className)} {...rest}>
      {loading && <Loader2 className="h-4 w-4 animate-spin" aria-hidden />}{children}
    </button>
  );
});

/* ---------- Card ---------- */
export function Card({ className, children, ...rest }: HTMLAttributes<HTMLDivElement>) {
  return <div className={clsx("glass rounded-xl2 border border-line shadow-soft", className)} {...rest}>{children}</div>;
}
export function SectionTitle({ title, hint, action }: { title: string; hint?: string; action?: ReactNode }) {
  return (
    <div className="flex items-start justify-between gap-3 mb-3">
      <div><h2 className="text-base font-semibold">{title}</h2>{hint && <p className="text-sm text-muted mt-0.5">{hint}</p>}</div>
      {action}
    </div>
  );
}
export function PageHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-3 mb-6">
      <div><h1 className="text-2xl md:text-3xl font-bold tracking-tight">{title}</h1>{subtitle && <p className="text-muted mt-1 max-w-2xl">{subtitle}</p>}</div>
      {action}
    </div>
  );
}

/* ---------- Risk ---------- */
const riskStyle: Record<RiskLevel, string> = {
  low: "bg-ok/10 text-ok border-ok/40", medium: "bg-warn/10 text-warn border-warn/40", high: "bg-danger/10 text-danger border-danger/40",
};
export function RiskIcon({ level, className }: { level: RiskLevel; className?: string }) {
  const I = level === "high" ? ShieldAlert : level === "medium" ? ShieldQuestion : ShieldCheck;
  return <I className={className} aria-hidden />;
}
export function RiskBadge({ level, score }: { level: RiskLevel; score?: number }) {
  return (
    <span className={clsx("inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold", riskStyle[level])}>
      <RiskIcon level={level} className="h-3.5 w-3.5" />{levelLabel[level]}{score !== undefined && <span className="opacity-80">· {score}</span>}
    </span>
  );
}
export function Pill({ children, tone = "neutral" }: { children: ReactNode; tone?: "neutral" | "brand" | "ok" | "warn" | "danger" }) {
  return <span className={clsx("inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium",
    tone === "neutral" && "border-line text-muted bg-surface2", tone === "brand" && "border-brand/40 text-brand bg-brand/10",
    tone === "ok" && "border-ok/40 text-ok bg-ok/10", tone === "warn" && "border-warn/40 text-warn bg-warn/10", tone === "danger" && "border-danger/40 text-danger bg-danger/10")}>{children}</span>;
}

/* ---------- Gauge (SVG meter, text alternative included) ---------- */
export function ScoreGauge({ score, level }: { score: number; level: RiskLevel }) {
  const r = 52, c = 2 * Math.PI * r, off = c * (1 - score / 100);
  const color = level === "high" ? "rgb(var(--danger))" : level === "medium" ? "rgb(var(--warn))" : "rgb(var(--ok))";
  return (
    <div className="relative h-36 w-36 shrink-0" role="img" aria-label={`Risk score ${score} out of 100, ${levelLabel[level]}`}>
      <svg viewBox="0 0 120 120" className="h-full w-full -rotate-90">
        <circle cx="60" cy="60" r={r} fill="none" stroke="rgb(var(--line))" strokeWidth="10" />
        <circle cx="60" cy="60" r={r} fill="none" stroke={color} strokeWidth="10" strokeLinecap="round" strokeDasharray={c} strokeDashoffset={off} style={{ transition: "stroke-dashoffset .8s ease" }} />
      </svg>
      <div className="absolute inset-0 grid place-items-center text-center">
        <div><div className="text-3xl font-bold leading-none">{score}</div><div className="text-[11px] text-muted mt-1">of 100</div></div>
      </div>
    </div>
  );
}

/* ---------- Feedback states ---------- */
export function Spinner({ label = "Loading…" }: { label?: string }) {
  return <div role="status" className="flex items-center gap-2 text-muted text-sm py-6 justify-center"><Loader2 className="h-4 w-4 animate-spin" aria-hidden />{label}</div>;
}
export function EmptyState({ icon, title, text, action }: { icon?: ReactNode; title: string; text?: string; action?: ReactNode }) {
  return (
    <div className="text-center py-10 px-4">
      {icon && <div className="mx-auto mb-3 grid h-12 w-12 place-items-center rounded-2xl bg-surface2 text-brand">{icon}</div>}
      <p className="font-semibold">{title}</p>{text && <p className="text-sm text-muted mt-1 max-w-md mx-auto">{text}</p>}
      {action && <div className="mt-4 flex justify-center">{action}</div>}
    </div>
  );
}
export function Banner({ kind = "info", title, children, action }: { kind?: "info" | "warn" | "error" | "success"; title?: string; children?: ReactNode; action?: ReactNode }) {
  const I = kind === "error" ? AlertTriangle : kind === "success" ? CheckCircle2 : kind === "warn" ? AlertTriangle : Info;
  const tone = { info: "border-brand/40 bg-brand/10", warn: "border-warn/40 bg-warn/10", error: "border-danger/40 bg-danger/10", success: "border-ok/40 bg-ok/10" }[kind];
  const icon = { info: "text-brand", warn: "text-warn", error: "text-danger", success: "text-ok" }[kind];
  return (
    <div role={kind === "error" ? "alert" : "status"} className={clsx("flex gap-3 rounded-xl border p-3 text-sm", tone)}>
      <I className={clsx("h-5 w-5 shrink-0 mt-0.5", icon)} aria-hidden />
      <div className="flex-1 min-w-0">{title && <p className="font-semibold">{title}</p>}{children && <div className={clsx(title && "text-muted mt-0.5")}>{children}</div>}</div>
      {action}
    </div>
  );
}

/* ---------- Modal (focus trap + Escape) ---------- */
export function Modal({ open, title, onClose, children, footer }: { open: boolean; title: string; onClose: () => void; children: ReactNode; footer?: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null); const tid = useId();
  useEffect(() => {
    if (!open) return;
    const prev = document.activeElement as HTMLElement | null;
    ref.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      if (e.key === "Tab" && ref.current) {
        const f = ref.current.querySelectorAll<HTMLElement>("button,[href],input,select,textarea,[tabindex]:not([tabindex='-1'])");
        if (!f.length) return;
        const first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    };
    document.addEventListener("keydown", onKey);
    return () => { document.removeEventListener("keydown", onKey); prev?.focus(); };
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 grid place-items-center p-4 bg-black/60" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div ref={ref} tabIndex={-1} role="dialog" aria-modal="true" aria-labelledby={tid} className="glass w-full max-w-md rounded-xl2 border border-line p-5 shadow-soft outline-none bg-surface">
        <div className="flex items-start justify-between gap-3"><h2 id={tid} className="text-lg font-semibold">{title}</h2>
          <button onClick={onClose} aria-label="Close dialog" className="rounded-lg p-1 text-muted hover:text-ink"><X className="h-5 w-5" /></button></div>
        <div className="mt-3 text-sm text-muted">{children}</div>
        {footer && <div className="mt-5 flex justify-end gap-2">{footer}</div>}
      </div>
    </div>
  );
}

/* ---------- Form controls ---------- */
export const Textarea = forwardRef<HTMLTextAreaElement, React.TextareaHTMLAttributes<HTMLTextAreaElement>>(function Textarea({ className, ...p }, ref) {
  return <textarea ref={ref} className={clsx("w-full rounded-xl border border-line bg-surface2/60 p-3 text-sm placeholder:text-muted/70 focus:border-brand outline-none", className)} {...p} />;
});
export const Input = forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(function Input({ className, ...p }, ref) {
  return <input ref={ref} className={clsx("w-full rounded-xl border border-line bg-surface2/60 px-3 py-2.5 text-sm placeholder:text-muted/70 focus:border-brand outline-none", className)} {...p} />;
});
export function Field({ label, htmlFor, hint, children }: { label: string; htmlFor: string; hint?: string; children: ReactNode }) {
  return <div><label htmlFor={htmlFor} className="mb-1.5 block text-sm font-medium">{label}</label>{children}{hint && <p className="mt-1 text-xs text-muted">{hint}</p>}</div>;
}
