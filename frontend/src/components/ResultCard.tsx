import { useState } from "react";
import { Link } from "react-router-dom";
import { Ban, Bot, ClipboardCopy, Download, FileJson, Info, ListChecks, MessageCircleQuestion, Trash2 } from "lucide-react";
import { api } from "../lib/api";
import { copyText, formatDate, levelLabel, typeLabel } from "../lib/format";
import type { Analysis } from "../lib/types";
import { useApp } from "../lib/store";
import { Banner, Button, Card, Pill, RiskBadge, ScoreGauge } from "./ui/ui";

function plainSummary(a: Analysis): string {
  return [
    `RakshaMitra Edge - ${levelLabel[a.risk_level]} (${a.risk_score}/100) - ${a.category_label}`,
    a.explanation ?? "",
    "Evidence:", ...(a.evidence ?? []).map((e) => `- ${e.label}`),
    "Recommended:", ...(a.recommended_actions ?? []).map((x) => `- ${x}`),
    "This is a heuristic screening result, not proof of fraud.",
  ].join("\n");
}

export function ResultCard({ a, onDelete }: { a: Analysis; onDelete?: (id: string) => void }) {
  const { notify } = useApp();
  const [showAll, setShowAll] = useState(false);
  const ev = a.evidence ?? [];
  const shown = showAll ? ev : ev.slice(0, 6);
  const rtl = a.language === "ur";
  return (
    <Card className="p-5 md:p-6" aria-live="polite" data-testid="result-card">
      <div className="flex flex-col gap-5 md:flex-row md:items-center">
        <ScoreGauge score={a.risk_score} level={a.risk_level} />
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <RiskBadge level={a.risk_level} />
            <Pill tone="brand">{a.category_label}</Pill>
            <Pill>{typeLabel[a.input_type]}</Pill>
            {a.source === "demo" && <Pill tone="warn">Demo record (fictional)</Pill>}
          </div>
          <p className="mt-3 text-sm leading-relaxed">{a.explanation}</p>
          <p className="mt-2 text-xs text-muted">Confidence: <b>{a.confidence}</b> · {formatDate(a.created_at)} · Score computed by the deterministic rules engine</p>
        </div>
      </div>

      {a.ai && (
        <div className="mt-5 rounded-xl border border-line bg-surface2/60 p-4" dir={rtl ? "rtl" : "ltr"} lang={a.language}>
          <div className="mb-2 flex items-center gap-2 text-sm font-semibold" dir="ltr">
            <Bot className="h-4 w-4 text-violet" aria-hidden />Plain-language explanation
            <Pill tone={a.ai.generated_by_model ? "brand" : "neutral"}>{a.ai.generated_by_model ? `AI · ${a.ai.provider_used}` : "Template (no AI model)"}</Pill>
          </div>
          <p className="text-sm font-medium">{a.ai.summary}</p>
          <p className="mt-1 text-sm text-muted">{a.ai.explanation}</p>
          <p className="mt-2 text-xs text-muted" dir="ltr">{a.ai.label}{a.ai.fallback_used && a.ai.fallback_reason ? ` Reason: ${a.ai.fallback_reason}` : ""}</p>
        </div>
      )}

      <div className="mt-6">
        <h3 className="mb-2 flex items-center gap-2 text-sm font-semibold"><ListChecks className="h-4 w-4 text-brand" aria-hidden />Evidence found ({ev.length})</h3>
        {ev.length === 0 ? (
          <p className="text-sm text-muted">No warning signs matched the rules. This does not guarantee the content is safe.</p>
        ) : (
          <ul className="space-y-2">
            {shown.map((e) => (
              <li key={e.rule_id} className="rounded-xl border border-line p-3 text-sm">
                <div className="flex flex-wrap items-center justify-between gap-2"><span className="font-medium">{e.label}</span>
                  <span className="text-xs text-muted">{e.source === "url" ? "link signal" : "message signal"} · weight {e.weight.toFixed(2)}</span></div>
                <p className="mt-1 text-muted">{e.detail}</p>
                {e.excerpt && <code className="mt-2 block overflow-x-auto rounded-lg bg-surface2 px-2 py-1 text-xs font-mono break-all">{e.excerpt}</code>}
                {a.ai?.generated_by_model && a.ai.notes?.[e.rule_id] && <p className="mt-2 text-xs text-violet">AI note: {a.ai.notes[e.rule_id]}</p>}
              </li>
            ))}
          </ul>
        )}
        {ev.length > 6 && <Button variant="ghost" size="sm" className="mt-2" onClick={() => setShowAll(!showAll)}>{showAll ? "Show fewer" : `Show all ${ev.length}`}</Button>}
      </div>

      <div className="mt-6 grid gap-4 md:grid-cols-2">
        <div><h3 className="mb-2 flex items-center gap-2 text-sm font-semibold text-ok"><ListChecks className="h-4 w-4" aria-hidden />Recommended actions</h3>
          <ul className="list-disc space-y-1.5 pl-5 text-sm">{(a.recommended_actions ?? []).map((x) => <li key={x}>{x}</li>)}</ul></div>
        <div><h3 className="mb-2 flex items-center gap-2 text-sm font-semibold text-danger"><Ban className="h-4 w-4" aria-hidden />Things to avoid</h3>
          <ul className="list-disc space-y-1.5 pl-5 text-sm">{(a.things_to_avoid ?? []).map((x) => <li key={x}>{x}</li>)}</ul></div>
      </div>

      {(a.extra?.linked_urls?.length ?? 0) > 0 && (
        <div className="mt-6"><h3 className="mb-2 text-sm font-semibold">Links found in the message (not opened)</h3>
          <ul className="space-y-1 text-sm">{(a.extra?.linked_urls ?? []).map((u: any) => (
            <li key={u.url} className="flex flex-wrap items-center gap-2"><code className="break-all font-mono text-xs">{u.url}</code><RiskBadge level={u.risk_level} score={u.risk_score} /></li>))}</ul></div>
      )}

      {a.input_type === "url" && a.extra?.domain && (
        <div className="mt-6 rounded-xl border border-line p-4 text-sm">
          <h3 className="mb-2 font-semibold">Link details (text analysis only - the link was not opened)</h3>
          <dl className="grid gap-x-6 gap-y-1.5 sm:grid-cols-2">
            <Row k="Original" v={a.extra.original_url} /><Row k="Normalized" v={a.extra.normalized_url} />
            <Row k="Real domain" v={a.extra.domain.registered_domain} /><Row k="Host" v={a.extra.domain.host} />
            <Row k="Sub-domains" v={a.extra.domain.subdomains?.join(".") || "none"} /><Row k="Scheme" v={a.extra.domain.scheme + (a.extra.domain.scheme_assumed ? " (assumed)" : "")} />
            <Row k="Port" v={a.extra.domain.port ?? "default"} /><Row k="Reputation lookup" v="not performed" />
          </dl>
        </div>
      )}

      <div className="mt-6"><Banner kind="info" title="Limitations">
        <ul className="list-disc pl-5 space-y-0.5">{(a.limitations ?? []).map((x) => <li key={x}>{x}</li>)}</ul></Banner></div>

      <div className="mt-5 flex flex-wrap items-center gap-2">
        <Button variant="secondary" size="sm" onClick={async () => { const ok = await copyText(plainSummary(a)); notify(ok ? "success" : "error", ok ? "Summary copied to clipboard." : "Could not copy. Select the text manually."); }}>
          <ClipboardCopy className="h-4 w-4" aria-hidden />Copy summary</Button>
        <a href={api.reportUrl(a.id, "md")} download><Button variant="secondary" size="sm" type="button"><Download className="h-4 w-4" aria-hidden />Report (.md)</Button></a>
        <a href={api.reportUrl(a.id, "json")} download><Button variant="secondary" size="sm" type="button"><FileJson className="h-4 w-4" aria-hidden />Report (.json)</Button></a>
        <Link to={`/assistant?analysis=${a.id}`}><Button variant="secondary" size="sm" type="button"><MessageCircleQuestion className="h-4 w-4" aria-hidden />Ask the assistant</Button></Link>
        {onDelete && <Button variant="danger" size="sm" onClick={() => onDelete(a.id)}><Trash2 className="h-4 w-4" aria-hidden />Delete</Button>}
        <span className="ml-auto flex items-center gap-1 text-xs text-muted"><Info className="h-3.5 w-3.5" aria-hidden />Processed on this device · cloud: {a.processing?.cloud ? "yes" : "no"}</span>
      </div>
    </Card>
  );
}
function Row({ k, v }: { k: string; v: unknown }) {
  return <div className="flex gap-2 min-w-0"><dt className="w-28 shrink-0 text-muted">{k}</dt><dd className="min-w-0 break-all font-mono text-xs leading-5">{String(v)}</dd></div>;
}
