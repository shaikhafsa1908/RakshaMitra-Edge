import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Download, FlaskConical, Search, Trash2 } from "lucide-react";
import { api } from "../lib/api";
import { formatDate, typeLabel } from "../lib/format";
import { useApp } from "../lib/store";
import type { Analysis, HistoryPage, InputType, RiskLevel } from "../lib/types";
import { ResultCard } from "../components/ResultCard";
import { Banner, Button, Card, EmptyState, Input, Modal, PageHeader, Pill, RiskBadge, Spinner } from "../components/ui/ui";

const PAGE = 20;
export default function History() {
  const { notify } = useApp();
  const [params, setParams] = useSearchParams(); const openId = params.get("open");
  const [search, setSearch] = useState(""); const [q, setQ] = useState(""); const [level, setLevel] = useState<"" | RiskLevel>("");
  const [type, setType] = useState<"" | InputType>(""); const [source, setSource] = useState<"" | "user" | "demo">("");
  const [offset, setOffset] = useState(0); const [page, setPage] = useState<HistoryPage | null>(null);
  const [loading, setLoading] = useState(true); const [err, setErr] = useState<string | null>(null);
  const [detail, setDetail] = useState<Analysis | null>(null); const [confirm, setConfirm] = useState(false);

  useEffect(() => { const t = setTimeout(() => { setQ(search); setOffset(0); }, 300); return () => clearTimeout(t); }, [search]);
  const load = useCallback(async () => {
    setLoading(true); setErr(null);
    try { setPage(await api.history({ search: q, level, input_type: type, source, limit: PAGE, offset })); }
    catch (e) { setErr(e instanceof Error ? e.message : "Could not load history."); } finally { setLoading(false); }
  }, [q, level, type, source, offset]);
  useEffect(() => { void load(); }, [load]);
  useEffect(() => { if (!openId) { setDetail(null); return; } api.analysis(openId).then(setDetail).catch(() => { notify("error", "That analysis no longer exists."); setParams({}); }); /* eslint-disable-next-line */ }, [openId]);

  async function del(id: string) {
    try { await api.deleteOne(id); notify("success", "Analysis deleted."); setParams({}); await load(); } catch (e) { notify("error", e instanceof Error ? e.message : "Delete failed."); }
  }
  async function clearAll() {
    try { const r = await api.clear("all"); setConfirm(false); notify("success", `Deleted ${r.deleted} record(s).`); setParams({}); setOffset(0); await load(); }
    catch (e) { notify("error", e instanceof Error ? e.message : "Could not clear history."); }
  }
  const sel = "rounded-xl border border-line bg-surface2 px-2.5 py-2 text-sm outline-none focus:border-brand";
  return (
    <>
      <PageHeader title="Analysis History" subtitle="Everything here is stored only on this computer, with sensitive values masked." action={
        <div className="flex gap-2"><a href={api.csvUrl(false)} download><Button variant="secondary" size="sm" type="button"><Download className="h-4 w-4" aria-hidden />Export CSV</Button></a>
          <Button variant="danger" size="sm" onClick={() => setConfirm(true)} disabled={!page?.total}><Trash2 className="h-4 w-4" aria-hidden />Clear all</Button></div>} />
      <Card className="p-4">
        <div className="grid gap-3 md:grid-cols-[1fr_auto_auto_auto]">
          <div className="relative"><Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" aria-hidden />
            <Input aria-label="Search history" className="pl-9" placeholder="Search masked content…" value={search} onChange={(e) => setSearch(e.target.value)} /></div>
          <select aria-label="Filter by risk level" className={sel} value={level} onChange={(e) => { setLevel(e.target.value as any); setOffset(0); }}><option value="">All risk levels</option><option value="high">High</option><option value="medium">Medium</option><option value="low">Low</option></select>
          <select aria-label="Filter by type" className={sel} value={type} onChange={(e) => { setType(e.target.value as any); setOffset(0); }}><option value="">All types</option><option value="message">Message</option><option value="url">Link</option><option value="screenshot">Screenshot</option><option value="voice">Voice</option></select>
          <select aria-label="Filter by record kind" className={sel} value={source} onChange={(e) => { setSource(e.target.value as any); setOffset(0); }}><option value="">Real + demo</option><option value="user">My analyses</option><option value="demo">Demo only</option></select>
        </div>
      </Card>
      <div className="mt-4">
        {err && <Banner kind="error" action={<Button size="sm" variant="secondary" onClick={() => void load()}>Retry</Button>}>{err}</Banner>}
        {loading && !page && <Spinner />}
        {page && page.items.length === 0 && !loading && (
          <Card><EmptyState icon={<Search className="h-6 w-6" />} title={q || level || type || source ? "No matching records" : "No history yet"} text={q || level || type || source ? "Try different filters." : "Analyses you run will appear here."}
            action={!q && !level && !type && !source ? <Button variant="secondary" onClick={async () => { try { await api.loadDemo(); notify("success", "Fictional demo records loaded (labeled Demo)."); await load(); } catch (e) { notify("error", e instanceof Error ? e.message : "Failed"); } }}><FlaskConical className="h-4 w-4" aria-hidden />Load demo records</Button> : undefined} /></Card>)}
        {page && page.items.length > 0 && (
          <Card className="divide-y divide-line">
            {page.items.map((a) => (
              <div key={a.id} className="flex flex-wrap items-center gap-3 p-3 hover:bg-surface2/50">
                <button className="flex min-w-0 flex-1 items-center gap-3 text-left" onClick={() => setParams({ open: a.id })} aria-label={`Open analysis: ${a.content_preview}`}>
                  <RiskBadge level={a.risk_level} score={a.risk_score} /><span className="min-w-0 flex-1 truncate text-sm">{a.content_preview}</span></button>
                <Pill>{typeLabel[a.input_type]}</Pill>{a.source === "demo" && <Pill tone="warn">Demo</Pill>}
                <span className="hidden text-xs text-muted md:block">{formatDate(a.created_at)}</span>
                <Button variant="ghost" size="sm" onClick={() => del(a.id)} aria-label="Delete analysis"><Trash2 className="h-4 w-4" aria-hidden /></Button>
              </div>))}
          </Card>)}
        {page && page.total > PAGE && (
          <div className="mt-3 flex items-center justify-between text-sm text-muted"><span>{offset + 1}–{Math.min(offset + PAGE, page.total)} of {page.total}</span>
            <div className="flex gap-2"><Button size="sm" variant="secondary" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE))}>Previous</Button><Button size="sm" variant="secondary" disabled={offset + PAGE >= page.total} onClick={() => setOffset(offset + PAGE)}>Next</Button></div></div>)}
      </div>
      {detail && <div className="mt-6"><div className="mb-2 flex justify-end"><Button variant="ghost" size="sm" onClick={() => setParams({})}>Close details</Button></div><ResultCard a={detail} onDelete={del} /></div>}
      <Modal open={confirm} onClose={() => setConfirm(false)} title="Delete all history?" footer={<><Button variant="secondary" onClick={() => setConfirm(false)}>Cancel</Button><Button variant="danger" onClick={clearAll}>Delete everything</Button></>}>
        This permanently deletes all {page?.total ?? ""} stored analyses, including demo records. This cannot be undone.</Modal>
    </>
  );
}
