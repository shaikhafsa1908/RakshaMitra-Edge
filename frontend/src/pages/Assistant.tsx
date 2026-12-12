import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Bot, Send, Sparkles } from "lucide-react";
import { api } from "../lib/api";
import { useApp } from "../lib/store";
import type { Analysis, AssistantAnswer } from "../lib/types";
import { LangSelect } from "../components/LangSelect";
import { ProviderStrip } from "../components/ProviderStrip";
import { Banner, Button, Card, Input, PageHeader, Pill, RiskBadge } from "../components/ui/ui";

const TOPICS: [string, string][] = [
  ["What is an OTP scam?", "OTP scams"], ["How does UPI collect-request fraud work?", "UPI fraud"], ["How do I check a suspicious link?", "Suspicious links"],
  ["Is this job offer a scam?", "Job offers"], ["What is a delivery fee scam?", "Delivery scams"], ["Someone asked me to install AnyDesk", "Remote access"],
  ["What should I do if I already shared my details?", "After sharing info"],
];
interface Turn { q: string; a: AssistantAnswer }

export default function Assistant() {
  const { lang, notify } = useApp();
  const [params] = useSearchParams(); const analysisId = params.get("analysis") || undefined;
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [q, setQ] = useState(""); const [turns, setTurns] = useState<Turn[]>([]); const [busy, setBusy] = useState(false); const [err, setErr] = useState<string | null>(null);

  useEffect(() => { if (!analysisId) return; api.analysis(analysisId).then(setAnalysis).catch(() => setErr("That analysis could not be found. It may have been deleted.")); }, [analysisId]);

  async function ask(question: string, withAnalysis = false) {
    setBusy(true); setErr(null);
    try { const a = await api.assistant(question, lang, withAnalysis ? analysisId : undefined); setTurns((t) => [...t, { q: question || "Explain this analysis", a }]); setQ(""); }
    catch (e) { setErr(e instanceof Error ? e.message : "The assistant could not answer."); notify("error", "The assistant could not answer."); }
    finally { setBusy(false); }
  }
  return (
    <>
      <PageHeader title="AI Safety Assistant" subtitle="Ask about scams in English, Hindi, Telugu or Urdu. Answers come from a built-in safety knowledge base; a local AI model rephrases them only when one is configured and available." action={<ProviderStrip />} />
      {analysis && (
        <Card className="mb-4 p-4"><div className="flex flex-wrap items-center gap-3"><Pill tone="brand">Selected analysis</Pill><RiskBadge level={analysis.risk_level} score={analysis.risk_score} /><span className="min-w-0 flex-1 truncate text-sm text-muted">{analysis.content_preview}</span>
          <Button size="sm" onClick={() => ask("", true)} loading={busy}><Sparkles className="h-4 w-4" aria-hidden />Explain this result</Button></div></Card>
      )}
      <Card className="p-5">
        <div className="flex flex-wrap gap-2">{TOPICS.map(([question, label]) => <Button key={label} variant="secondary" size="sm" onClick={() => ask(question)} disabled={busy}>{label}</Button>)}</div>
        <form className="mt-4 flex gap-2" onSubmit={(e) => { e.preventDefault(); if (q.trim()) void ask(q.trim(), !!analysisId); }}>
          <Input aria-label="Your question" value={q} onChange={(e) => setQ(e.target.value)} maxLength={600} dir="auto" placeholder="Type your question…" />
          <Button type="submit" loading={busy} disabled={!q.trim()}><Send className="h-4 w-4" aria-hidden /><span className="sr-only sm:not-sr-only">Ask</span></Button>
        </form>
        <div className="mt-3"><LangSelect id="lang-a" /></div>
      </Card>
      {err && <div className="mt-4"><Banner kind="error">{err}</Banner></div>}
      <div className="mt-6 space-y-4" aria-live="polite">
        {turns.length === 0 && !busy && <p className="text-center text-sm text-muted">Pick a topic or type a question to begin.</p>}
        {[...turns].reverse().map((t, i) => (
          <Card key={turns.length - i} className="p-5">
            <p className="text-sm text-muted">You asked</p><p className="font-medium" dir="auto">{t.q}</p>
            <div className="mt-3 flex items-center gap-2 text-sm font-semibold"><Bot className="h-4 w-4 text-violet" aria-hidden />Answer<Pill tone={t.a.ai_generated ? "brand" : "neutral"}>{t.a.ai_generated ? `AI · ${t.a.provider_used}` : "Knowledge base (no AI model)"}</Pill></div>
            <p className="mt-2 whitespace-pre-line text-sm leading-relaxed" dir={t.a.language === "ur" ? "rtl" : "auto"} lang={t.a.language}>{t.a.answer}</p>
            <p className="mt-3 text-xs text-muted">{t.a.label}{t.a.fallback_reason ? ` Reason: ${t.a.fallback_reason}` : ""}</p>
          </Card>))}
      </div>
    </>
  );
}
