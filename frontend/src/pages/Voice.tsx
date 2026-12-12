import { useCallback, useEffect, useRef, useState } from "react";
import { AudioLines, FileAudio, ScanSearch, UploadCloud, X } from "lucide-react";
import clsx from "clsx";
import { api } from "../lib/api";
import { useApp } from "../lib/store";
import type { Analysis } from "../lib/types";
import { LangSelect } from "../components/LangSelect";
import { ProviderStrip } from "../components/ProviderStrip";
import { ResultCard } from "../components/ResultCard";
import { Waveform } from "../components/Waveform";
import { Banner, Button, Card, PageHeader, Textarea } from "../components/ui/ui";

const EXT = [".wav", ".mp3", ".ogg", ".flac", ".m4a", ".webm"];
const MAX_MB = 25;

export default function Voice() {
  const { lang, notify } = useApp();
  const [file, setFile] = useState<File | null>(null); const [url, setUrl] = useState<string | null>(null);
  const [text, setText] = useState(""); const [meta, setMeta] = useState<string>("");
  const [busy, setBusy] = useState<"" | "stt" | "analyze">(""); const [err, setErr] = useState<string | null>(null);
  const [sttDown, setSttDown] = useState(false); const [res, setRes] = useState<Analysis | null>(null);
  const [drag, setDrag] = useState(false); const input = useRef<HTMLInputElement>(null);
  useEffect(() => () => { if (url) URL.revokeObjectURL(url); }, [url]);

  const pick = useCallback((f: File | undefined | null) => {
    setErr(null); setRes(null); if (!f) return;
    if (!EXT.some((e) => f.name.toLowerCase().endsWith(e))) { setErr("Unsupported audio type. Use WAV, MP3, OGG, FLAC, M4A or WebM."); return; }
    if (f.size > MAX_MB * 1024 * 1024) { setErr(`That file is larger than ${MAX_MB} MB.`); return; }
    setFile(f); setText(""); setMeta(""); setSttDown(false);
    setUrl((o) => { if (o) URL.revokeObjectURL(o); return URL.createObjectURL(f); });
  }, []);

  async function transcribe() {
    if (!file) return; setBusy("stt"); setErr(null);
    try {
      const r = await api.extractAudio(file); setText(r.text);
      setMeta(`Transcribed locally with ${r.backend} in ${Math.round(r.latency_ms)} ms (measured on this device). ${r.note}`);
      if (!r.text.trim()) setErr("No speech was recognized. Type the transcript below.");
    } catch (e: any) {
      if (e?.code === "stt_unavailable") { setSttDown(true); setErr(e.message); } else setErr(e instanceof Error ? e.message : "Transcription failed.");
    } finally { setBusy(""); }
  }
  async function analyze() {
    setBusy("analyze"); setErr(null);
    try { setRes(await api.analyzeExtracted(text, "voice", lang)); } catch (e) { setErr(e instanceof Error ? e.message : "Analysis failed."); } finally { setBusy(""); }
  }
  async function del(id: string) { try { await api.deleteOne(id); setRes(null); notify("success", "Analysis deleted."); } catch (e) { notify("error", e instanceof Error ? e.message : "Delete failed."); } }
  function reset() { setFile(null); setUrl(null); setText(""); setMeta(""); setRes(null); setErr(null); setSttDown(false); if (input.current) input.current.value = ""; }

  return (
    <>
      <PageHeader title="Voice Scam Analyzer" subtitle="Upload a recorded call or voice note. It is transcribed on this device when a local speech model is installed; you can always type or correct the transcript." action={<ProviderStrip />} />
      <Banner kind="info" title="What this does and does not do">It analyzes the words in an uploaded recording. It does not record from a microphone, monitor calls in real time, identify speakers, or detect cloned voices.</Banner>
      <Card className="mt-4 p-5">
        {!file ? (
          <div onDragOver={(e) => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)} onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files?.[0]); }}
            className={clsx("grid place-items-center rounded-xl2 border-2 border-dashed p-10 text-center transition", drag ? "border-brand bg-brand/10" : "border-line")}>
            <UploadCloud className="h-10 w-10 text-brand" aria-hidden /><p className="mt-3 font-semibold">Drag and drop an audio file here</p>
            <p className="text-sm text-muted">WAV, MP3, OGG, FLAC, M4A, WebM · up to {MAX_MB} MB · the file is not stored</p>
            <Button className="mt-4" variant="secondary" onClick={() => input.current?.click()}><FileAudio className="h-4 w-4" aria-hidden />Choose audio</Button>
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2">
            <div className="space-y-3">
              <div className="flex items-center justify-between text-sm"><span className="truncate font-medium">{file.name}</span><Button variant="ghost" size="sm" onClick={reset}><X className="h-4 w-4" aria-hidden />Remove</Button></div>
              {url && <audio controls src={url} className="w-full" aria-label="Audio playback" />}
              <Waveform file={file} />
              <Button onClick={transcribe} loading={busy === "stt"} disabled={sttDown}><AudioLines className="h-4 w-4" aria-hidden />Transcribe locally</Button>
            </div>
            <div>
              <label htmlFor="tr" className="mb-1.5 block text-sm font-medium">Transcript (editable)</label>
              <Textarea id="tr" rows={10} value={text} onChange={(e) => setText(e.target.value)} placeholder={sttDown ? "Speech recognition is unavailable on this device. Type the transcript here." : "Click “Transcribe locally”, or type the transcript."} />
              {meta && <p className="mt-1 text-xs text-muted">{meta}</p>}
              <div className="mt-3 flex flex-wrap items-center gap-2"><Button onClick={analyze} loading={busy === "analyze"} disabled={!text.trim()}><ScanSearch className="h-4 w-4" aria-hidden />Analyze transcript</Button><div className="ml-auto"><LangSelect id="lang-v" /></div></div>
            </div>
          </div>
        )}
        <input ref={input} type="file" accept={EXT.join(",") + ",audio/*"} className="sr-only" aria-label="Choose audio file" onChange={(e) => pick(e.target.files?.[0])} />
      </Card>
      <div className="mt-6 space-y-4">
        {err && <Banner kind={sttDown ? "warn" : "error"} title={sttDown ? "Speech-to-text unavailable - manual transcript enabled" : "Problem"}>{err}</Banner>}
        {res && <><Banner kind="warn" title="Transcript limitations">Automatic transcripts can contain errors, and tone of voice is not analyzed. Treat the result as a hint, not proof.</Banner><ResultCard a={res} onDelete={del} /></>}
      </div>
    </>
  );
}
