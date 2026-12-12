import { useState } from "react";
import { Eraser, Link2, ShieldAlert } from "lucide-react";
import { api } from "../lib/api";
import { SAMPLE_URLS } from "../lib/samples";
import { useApp } from "../lib/store";
import type { Analysis } from "../lib/types";
import { LangSelect } from "../components/LangSelect";
import { ProviderStrip } from "../components/ProviderStrip";
import { ResultCard } from "../components/ResultCard";
import { Banner, Button, Card, Input, PageHeader } from "../components/ui/ui";

export default function LinkScanner() {
  const { lang, notify } = useApp();
  const [url, setUrl] = useState(""); const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null); const [res, setRes] = useState<Analysis | null>(null);

  async function run(e?: React.FormEvent) {
    e?.preventDefault(); setBusy(true); setErr(null);
    try { setRes(await api.analyzeUrl(url.trim(), lang)); }
    catch (x) { setRes(null); setErr(x instanceof Error ? x.message : "Analysis failed."); }
    finally { setBusy(false); }
  }
  async function del(id: string) {
    try { await api.deleteOne(id); setRes(null); notify("success", "Analysis deleted."); } catch (x) { notify("error", x instanceof Error ? x.message : "Delete failed."); }
  }
  return (
    <>
      <PageHeader title="Smart Link Scanner" subtitle="Checks the text of a link for shorteners, IP hosts, look-alike and punycode domains, encoding tricks, odd ports and credential or payment patterns." action={<ProviderStrip />} />
      <Banner kind="info" title="The link is never opened">RakshaMitra analyzes only the characters in the address. No request is made to the site and no reputation database is consulted, so a domain is never labeled “malicious” or “safe”.</Banner>
      <Card className="mt-4 p-5">
        <form onSubmit={run}>
          <label htmlFor="url" className="mb-2 block text-sm font-medium">Link to check</label>
          <Input id="url" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://example.com/…" inputMode="url" autoComplete="off" spellCheck={false} />
          <div className="mt-4 flex flex-wrap items-center gap-2">
            <Button type="submit" loading={busy} disabled={!url.trim()}><Link2 className="h-4 w-4" aria-hidden />Scan link</Button>
            <Button type="button" variant="ghost" onClick={() => { setUrl(""); setRes(null); setErr(null); }} disabled={busy || (!url && !res)}><Eraser className="h-4 w-4" aria-hidden />Clear</Button>
            <div className="ml-auto"><LangSelect /></div>
          </div>
        </form>
        <div className="mt-4 border-t border-line pt-3"><p className="mb-2 text-xs font-medium uppercase tracking-wide text-muted">Fictional examples (do not open them)</p>
          <div className="flex flex-wrap gap-2">{SAMPLE_URLS.map((s) => <Button key={s.label} variant="secondary" size="sm" onClick={() => { setUrl(s.url); setRes(null); setErr(null); }}>{s.label}</Button>)}</div></div>
      </Card>
      <div className="mt-6 space-y-4">
        {err && <Banner kind="error" title="Could not analyze this link">{err}</Banner>}
        {res && res.risk_level !== "low" && <Banner kind="warn" title="Do not open this link"><span className="inline-flex items-center gap-1"><ShieldAlert className="h-4 w-4" aria-hidden />If you need this service, type its official address yourself or use its app.</span></Banner>}
        {res && <ResultCard a={res} onDelete={del} />}
      </div>
    </>
  );
}
