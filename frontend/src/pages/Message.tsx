import { useState } from "react";
import { Eraser, ScanSearch } from "lucide-react";
import { api } from "../lib/api";
import { SAMPLE_MESSAGES } from "../lib/samples";
import { useApp } from "../lib/store";
import type { Analysis } from "../lib/types";
import { LangSelect } from "../components/LangSelect";
import { ProviderStrip } from "../components/ProviderStrip";
import { ResultCard } from "../components/ResultCard";
import { Banner, Button, Card, PageHeader, Textarea } from "../components/ui/ui";

export default function Message() {
  const { lang, notify } = useApp();
  const [text, setText] = useState(""); const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null); const [res, setRes] = useState<Analysis | null>(null);
  const MAX = 10000;

  async function run() {
    setBusy(true); setErr(null);
    try { setRes(await api.analyzeMessage(text, lang)); }
    catch (e) { setRes(null); setErr(e instanceof Error ? e.message : "Analysis failed."); }
    finally { setBusy(false); }
  }
  async function del(id: string) {
    try { await api.deleteOne(id); setRes(null); notify("success", "Analysis deleted."); } catch (e) { notify("error", e instanceof Error ? e.message : "Delete failed."); }
  }
  return (
    <>
      <PageHeader title="Message Guardian" subtitle="Paste an SMS, WhatsApp-style message, email, banking or delivery notice, job offer or payment request. Rules look for scam patterns and show exactly what they found." action={<ProviderStrip />} />
      <Card className="p-5">
        <label htmlFor="msg" className="mb-2 block text-sm font-medium">Message text</label>
        <Textarea id="msg" rows={7} value={text} maxLength={MAX} onChange={(e) => setText(e.target.value)} placeholder="Paste the suspicious message here…" />
        <div className="mt-1 flex justify-between text-xs text-muted"><span>OTPs, passwords, card numbers, CVV and PINs are masked before anything is stored.</span><span>{text.length}/{MAX}</span></div>
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <Button onClick={run} loading={busy} disabled={!text.trim()}><ScanSearch className="h-4 w-4" aria-hidden />Analyze message</Button>
          <Button variant="ghost" onClick={() => { setText(""); setRes(null); setErr(null); }} disabled={busy || (!text && !res)}><Eraser className="h-4 w-4" aria-hidden />Clear</Button>
          <div className="ml-auto"><LangSelect /></div>
        </div>
        <div className="mt-4 border-t border-line pt-3"><p className="mb-2 text-xs font-medium uppercase tracking-wide text-muted">Fictional examples</p>
          <div className="flex flex-wrap gap-2">{SAMPLE_MESSAGES.map((s) => <Button key={s.label} variant="secondary" size="sm" onClick={() => { setText(s.text); setRes(null); setErr(null); }}>{s.label}</Button>)}</div></div>
      </Card>
      <div className="mt-6 space-y-4">
        {err && <Banner kind="error" title="Could not analyze">{err}</Banner>}
        {busy && !res && <Card className="p-8 text-center text-sm text-muted" role="status">Analyzing on this device…</Card>}
        {res && <ResultCard a={res} onDelete={del} />}
      </div>
    </>
  );
}
