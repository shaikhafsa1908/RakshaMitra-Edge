import { useCallback, useEffect, useRef, useState } from "react";
import { FileImage, ScanText, ScanSearch, UploadCloud, X } from "lucide-react";
import { api } from "../lib/api";
import { useApp } from "../lib/store";
import type { Analysis } from "../lib/types";
import { LangSelect } from "../components/LangSelect";
import { ProviderStrip } from "../components/ProviderStrip";
import { ResultCard } from "../components/ResultCard";
import { Banner, Button, Card, PageHeader, Textarea } from "../components/ui/ui";
import clsx from "clsx";

const TYPES = ["image/png", "image/jpeg", "image/webp"];
const MAX_MB = 8;

export default function Screenshot() {
  const { lang, notify } = useApp();
  const [file, setFile] = useState<File | null>(null); const [preview, setPreview] = useState<string | null>(null);
  const [text, setText] = useState(""); const [extracted, setExtracted] = useState(false); const [warn, setWarn] = useState("");
  const [busy, setBusy] = useState<"" | "ocr" | "analyze">(""); const [err, setErr] = useState<string | null>(null);
  const [ocrDown, setOcrDown] = useState(false); const [res, setRes] = useState<Analysis | null>(null);
  const [drag, setDrag] = useState(false); const input = useRef<HTMLInputElement>(null);

  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview); }, [preview]);

  const pick = useCallback((f: File | undefined | null) => {
    setErr(null); setRes(null);
    if (!f) return;
    if (!TYPES.includes(f.type)) { setErr("Only PNG, JPEG or WebP screenshots are supported."); return; }
    if (f.size > MAX_MB * 1024 * 1024) { setErr(`That image is larger than ${MAX_MB} MB.`); return; }
    setFile(f); setText(""); setExtracted(false); setOcrDown(false); setWarn("");
    setPreview((old) => { if (old) URL.revokeObjectURL(old); return URL.createObjectURL(f); });
  }, []);

  async function ocr() {
    if (!file) return; setBusy("ocr"); setErr(null);
    try {
      const r = await api.extractScreenshot(file);
      setText(r.text); setExtracted(true); setWarn(r.warning);
      if (!r.text.trim()) setErr("No readable text was found. Type or paste the text from the screenshot below.");
    } catch (e: any) {
      if (e?.code === "ocr_unavailable") { setOcrDown(true); setErr(e.message); } else setErr(e instanceof Error ? e.message : "Text extraction failed.");
    } finally { setBusy(""); }
  }
  async function analyze() {
    setBusy("analyze"); setErr(null);
    try { setRes(await api.analyzeExtracted(text, "screenshot", lang)); }
    catch (e) { setErr(e instanceof Error ? e.message : "Analysis failed."); }
    finally { setBusy(""); }
  }
  async function del(id: string) { try { await api.deleteOne(id); setRes(null); notify("success", "Analysis deleted."); } catch (e) { notify("error", e instanceof Error ? e.message : "Delete failed."); } }
  function reset() { setFile(null); setPreview(null); setText(""); setExtracted(false); setRes(null); setErr(null); setOcrDown(false); if (input.current) input.current.value = ""; }

  return (
    <>
      <PageHeader title="Screenshot Analyzer" subtitle="Upload a screenshot of a chat, SMS or email. Text is extracted on this device with OCR, shown to you for correction, then checked by the same rules engine." action={<ProviderStrip />} />
      <Card className="p-5">
        {!file ? (
          <div onDragOver={(e) => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)}
            onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files?.[0]); }}
            className={clsx("grid place-items-center rounded-xl2 border-2 border-dashed p-10 text-center transition", drag ? "border-brand bg-brand/10" : "border-line")}>
            <UploadCloud className="h-10 w-10 text-brand" aria-hidden />
            <p className="mt-3 font-semibold">Drag and drop a screenshot here</p>
            <p className="text-sm text-muted">PNG, JPEG or WebP · up to {MAX_MB} MB · the file is not stored</p>
            <Button className="mt-4" variant="secondary" onClick={() => input.current?.click()}><FileImage className="h-4 w-4" aria-hidden />Choose image</Button>
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2">
            <div><div className="flex items-center justify-between text-sm"><span className="truncate font-medium">{file.name}</span>
              <Button variant="ghost" size="sm" onClick={reset} aria-label="Remove image"><X className="h-4 w-4" aria-hidden />Remove</Button></div>
              {preview && <img src={preview} alt="Uploaded screenshot preview" className="mt-2 max-h-80 w-full rounded-xl border border-line object-contain bg-surface2" />}
              <Button className="mt-3" onClick={ocr} loading={busy === "ocr"} disabled={ocrDown}><ScanText className="h-4 w-4" aria-hidden />Extract text (OCR)</Button></div>
            <div>
              <label htmlFor="ocrtext" className="mb-1.5 block text-sm font-medium">{extracted ? "Extracted text (editable)" : "Text from the screenshot"}</label>
              <Textarea id="ocrtext" rows={10} value={text} onChange={(e) => setText(e.target.value)} placeholder={ocrDown ? "OCR is unavailable. Type or paste the text from the screenshot here." : "Click “Extract text”, or type the text here."} />
              {warn && <p className="mt-1 text-xs text-warn">{warn}</p>}
              <div className="mt-3 flex flex-wrap items-center gap-2"><Button onClick={analyze} loading={busy === "analyze"} disabled={!text.trim()}><ScanSearch className="h-4 w-4" aria-hidden />Analyze text</Button><div className="ml-auto"><LangSelect id="lang-s" /></div></div>
            </div>
          </div>
        )}
        <input ref={input} type="file" accept={TYPES.join(",")} className="sr-only" aria-label="Choose screenshot file" onChange={(e) => pick(e.target.files?.[0])} />
      </Card>
      <div className="mt-6 space-y-4">
        {err && <Banner kind={ocrDown ? "warn" : "error"} title={ocrDown ? "OCR unavailable - manual entry enabled" : "Problem"}>{err}</Banner>}
        {res && <ResultCard a={res} onDelete={del} />}
      </div>
    </>
  );
}
