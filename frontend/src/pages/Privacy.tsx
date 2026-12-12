import { useState } from "react";
import { Link } from "react-router-dom";
import { Check, Cloud, Database, EyeOff, FileX2, HardDrive, Trash2 } from "lucide-react";
import { api } from "../lib/api";
import { useApp } from "../lib/store";
import { useAsync } from "../lib/useAsync";
import { Banner, Button, Card, Modal, PageHeader, Pill, SectionTitle, Spinner } from "../components/ui/ui";

export default function Privacy() {
  const { notify } = useApp();
  const { data: p, error, loading, reload } = useAsync(() => api.privacyStatus(), []);
  const [confirm, setConfirm] = useState<"" | "all" | "demo">("");
  async function clear(scope: "all" | "demo") {
    try { const r = await api.clear(scope); notify("success", `Deleted ${r.deleted} record(s).`); setConfirm(""); await reload(); } catch (e) { notify("error", e instanceof Error ? e.message : "Delete failed."); }
  }
  return (
    <>
      <PageHeader title="Privacy Center" subtitle="Exactly what is processed, what is stored and how to delete it." />
      {loading && !p && <Spinner />}
      {error && <Banner kind="error">{error}</Banner>}
      {p && (
        <div className="space-y-6">
          <div className="grid gap-4 md:grid-cols-3">
            <Card className="p-5"><div className="flex items-center gap-2 text-sm text-muted"><HardDrive className="h-4 w-4" aria-hidden />Processing</div><p className="mt-2 text-lg font-semibold">On this device</p><p className="text-sm text-muted">Local processing: {p.local_processing ? "active" : "inactive"}</p></Card>
            <Card className="p-5"><div className="flex items-center gap-2 text-sm text-muted"><Cloud className="h-4 w-4" aria-hidden />Cloud processing</div><p className="mt-2 text-lg font-semibold">{p.cloud_processing ? "Yes" : "None"}</p><p className="text-sm text-muted">Content leaves device: {p.content_leaves_device ? "yes" : "no"}</p></Card>
            <Card className="p-5"><div className="flex items-center gap-2 text-sm text-muted"><Database className="h-4 w-4" aria-hidden />Stored analyses</div><p className="mt-2 text-lg font-semibold">{p.stored_analysis_count}</p><p className="text-sm text-muted">{p.demo_record_count} demo record(s) · {p.retention}</p></Card>
          </div>
          <Banner kind="info" title="How this is guaranteed - and what it is not">{p.explanation}</Banner>

          <Card className="p-5"><SectionTitle title="Active AI provider" />
            <div className="flex flex-wrap items-center gap-2 text-sm"><Pill tone="brand">{p.active_provider}</Pill><span>{p.provider_state}</span></div>
            <p className="mt-2 text-sm text-muted">{p.ai_model_in_use ? "A local AI model writes the plain-language explanations." : "No AI model is running; explanations come from templates. The risk score always comes from the rules engine."}
              {" "}OCR: {p.ocr_processing}. Speech recognition: {p.stt_processing}. Model downloads allowed: {p.model_downloads_allowed ? "yes" : "no"}.</p>
            <Link to="/settings" className="mt-2 inline-block text-sm text-brand hover:underline">See technical status</Link></Card>

          <div className="grid gap-6 md:grid-cols-2">
            <Card className="p-5"><SectionTitle title="What is stored" /><ul className="space-y-2 text-sm">{p.stored.map((s) => <li key={s} className="flex gap-2"><Check className="mt-0.5 h-4 w-4 shrink-0 text-ok" aria-hidden />{s}</li>)}</ul></Card>
            <Card className="p-5"><SectionTitle title="What is NOT stored" /><ul className="space-y-2 text-sm">{p.not_stored.map((s) => <li key={s} className="flex gap-2"><FileX2 className="mt-0.5 h-4 w-4 shrink-0 text-brand" aria-hidden />{s}</li>)}</ul></Card>
          </div>
          <Card className="p-5"><SectionTitle title="Sensitive-data masking" /><p className="mb-2 flex items-center gap-2 text-sm text-muted"><EyeOff className="h-4 w-4" aria-hidden />Masked before storing, reporting or passing text to any model:</p>
            <div className="flex flex-wrap gap-2">{p.redaction.covers.map((c) => <Pill key={c}>{c}</Pill>)}</div></Card>

          <Card className="p-5"><SectionTitle title="Your data controls" hint="Deletion is permanent." />
            <div className="flex flex-wrap gap-2"><Link to="/history"><Button variant="secondary">Review &amp; delete individual analyses</Button></Link>
              <Button variant="danger" onClick={() => setConfirm("demo")} disabled={p.demo_record_count === 0}><Trash2 className="h-4 w-4" aria-hidden />Delete demo records</Button>
              <Button variant="danger" onClick={() => setConfirm("all")} disabled={p.stored_analysis_count + p.demo_record_count === 0}><Trash2 className="h-4 w-4" aria-hidden />Clear all history</Button></div></Card>
        </div>)}
      <Modal open={confirm !== ""} onClose={() => setConfirm("")} title={confirm === "all" ? "Clear all history?" : "Delete demo records?"}
        footer={<><Button variant="secondary" onClick={() => setConfirm("")}>Cancel</Button><Button variant="danger" onClick={() => confirm && clear(confirm)}>Delete</Button></>}>
        {confirm === "all" ? "This permanently deletes every stored analysis." : "This permanently deletes the fictional demo records. Your own analyses are not affected."}</Modal>
    </>
  );
}
