import { CheckCircle2, Info, TriangleAlert, X } from "lucide-react";
import clsx from "clsx";
import { useApp } from "../../lib/store";

export function Toaster() {
  const { toasts, dismiss } = useApp();
  return (
    <div className="fixed bottom-4 right-4 z-[60] flex w-[min(92vw,22rem)] flex-col gap-2" aria-live="polite">
      {toasts.map((t) => {
        const I = t.kind === "success" ? CheckCircle2 : t.kind === "error" ? TriangleAlert : Info;
        return (
          <div key={t.id} role={t.kind === "error" ? "alert" : "status"}
            className={clsx("glass flex items-start gap-2 rounded-xl border p-3 text-sm shadow-soft bg-surface",
              t.kind === "success" && "border-ok/50", t.kind === "error" && "border-danger/50", t.kind === "info" && "border-brand/50")}>
            <I className={clsx("mt-0.5 h-4 w-4 shrink-0", t.kind === "success" && "text-ok", t.kind === "error" && "text-danger", t.kind === "info" && "text-brand")} aria-hidden />
            <p className="flex-1">{t.text}</p>
            <button onClick={() => dismiss(t.id)} aria-label="Dismiss notification" className="text-muted hover:text-ink"><X className="h-4 w-4" /></button>
          </div>
        );
      })}
    </div>
  );
}
