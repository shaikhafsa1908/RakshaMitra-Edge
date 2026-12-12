import { CheckCircle2, CircleDashed, CircleHelp, CircleX, Cpu, Moon, Sun } from "lucide-react";
import clsx from "clsx";
import { api } from "../lib/api";
import { useApp } from "../lib/store";
import type { Lang } from "../lib/types";
import { useAsync } from "../lib/useAsync";
import { Banner, Button, Card, Field, Input, PageHeader, Pill, SectionTitle, Spinner } from "../components/ui/ui";

const stageIcon: Record<string, React.ReactNode> = {
  yes: <CheckCircle2 className="h-5 w-5 text-ok" aria-label="Yes" />, detected: <CheckCircle2 className="h-5 w-5 text-ok" aria-label="Detected" />,
  partial: <CircleDashed className="h-5 w-5 text-warn" aria-label="Partial" />, pending: <CircleHelp className="h-5 w-5 text-warn" aria-label="Pending" />,
  not_detected: <CircleX className="h-5 w-5 text-muted" aria-label="Not detected" />, not_measured: <CircleX className="h-5 w-5 text-muted" aria-label="Not measured" />,
};
const kv = (k: string, v: unknown) => <div key={k} className="flex justify-between gap-4 py-1.5 text-sm"><dt className="text-muted">{k}</dt><dd className="text-right font-mono text-xs leading-5 break-all">{String(v)}</dd></div>;

export default function Settings() {
  const { theme, setTheme, lang, setLang, name, setName, notify } = useApp();
  const { data: s, loading, error, reload } = useAsync(() => api.systemStatus(), []);
  return (
    <>
      <PageHeader title="Settings" subtitle="Preferences and the real, live technical status of this installation." />
      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-5"><SectionTitle title="Preferences" hint="Stored only in this browser." />
          <div className="space-y-4">
            <Field label="Your name (optional, for the welcome message)" htmlFor="nm"><Input id="nm" value={name} maxLength={40} onChange={(e) => setName(e.target.value)} placeholder="e.g. Demo User 01" /></Field>
            <Field label="Default explanation language" htmlFor="dl"><select id="dl" value={lang} onChange={(e) => { setLang(e.target.value as Lang); notify("success", "Default language saved."); }} className="w-full rounded-xl border border-line bg-surface2/60 px-3 py-2.5 text-sm">
              <option value="en">English</option><option value="hi">हिन्दी (Hindi)</option><option value="te">తెలుగు (Telugu)</option><option value="ur">اردو (Urdu)</option></select></Field>
            <div><span className="mb-1.5 block text-sm font-medium">Theme</span><div className="flex gap-2" role="group" aria-label="Theme">
              <Button variant={theme === "dark" ? "primary" : "secondary"} onClick={() => setTheme("dark")} aria-pressed={theme === "dark"}><Moon className="h-4 w-4" aria-hidden />Dark</Button>
              <Button variant={theme === "light" ? "primary" : "secondary"} onClick={() => setTheme("light")} aria-pressed={theme === "light"}><Sun className="h-4 w-4" aria-hidden />Light</Button></div></div>
            <Banner kind="info" title="AI provider is chosen at startup">The provider is set with the RM_AI_PROVIDER environment variable (mock, transformers or qualcomm) and shown read-only below. See docs/snapdragon.md.</Banner>
          </div></Card>

        <Card className="p-5"><SectionTitle title="Application" />
          {loading && !s && <Spinner />}{error && <Banner kind="error" action={<Button size="sm" variant="secondary" onClick={() => void reload()}>Retry</Button>}>{error}</Banner>}
          {s && <dl className="divide-y divide-line">{kv("Name", s.app.name)}{kv("Version", s.app.version)}{kv("Project owner", s.app.owner)}{kv("Active provider", s.active_provider)}
            {kv("Max message length", `${s.limits.max_text_chars} characters`)}{kv("Max image size", `${s.limits.max_image_mb} MB`)}{kv("Max audio size", `${s.limits.max_audio_mb} MB`)}</dl>}</Card>
      </div>

      {s && (
        <div className="mt-6 space-y-6">
          <Card className="p-5"><SectionTitle title="AI providers" hint="Real status read from the backend right now." />
            <div className="grid gap-4 md:grid-cols-3">
              {s.providers.map((p) => (
                <div key={p.name} className={clsx("rounded-xl border p-4", p.name === s.active_provider ? "border-brand/60 bg-brand/5" : "border-line")}>
                  <div className="flex items-center justify-between"><span className="flex items-center gap-2 font-semibold"><Cpu className="h-4 w-4 text-brand" aria-hidden />{p.name}</span>{p.name === s.active_provider && <Pill tone="brand">Active</Pill>}</div>
                  <dl className="mt-2 divide-y divide-line">{kv("State", p.state)}{kv("Available", p.available ? "yes" : "no")}{kv("AI model in use", p.ai_model_in_use && p.available ? "yes" : "no")}{kv("Model", p.model_name ?? "none")}{kv("Model loaded", p.model_loaded ? "yes" : "no")}
                    {kv("Runtime", p.runtime ?? "n/a")}{kv("Processing", p.processing_location)}{kv("Cloud processing", p.cloud_processing ? "yes" : "no")}{kv("Latency", p.last_latency_ms !== null ? `${p.last_latency_ms} ms - ${p.latency_note}` : p.latency_note)}</dl>
                  {p.reason && <p className="mt-2 text-xs text-warn">{p.reason}</p>}
                </div>))}
            </div></Card>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card className="p-5"><SectionTitle title="Device" /><dl className="divide-y divide-line">{Object.entries(s.device).map(([k, v]) => kv(k.replace(/_/g, " "), v))}</dl></Card>
            <Card className="p-5"><SectionTitle title="OCR and speech-to-text" /><dl className="divide-y divide-line">
              {kv("OCR available", s.ocr.available ? "yes" : "no")}{kv("OCR engine", s.ocr.engine ?? "none")}{s.ocr.reason && kv("OCR note", s.ocr.reason)}
              {kv("Speech-to-text available", s.speech_to_text.available ? "yes" : "no")}{kv("STT backend", s.speech_to_text.backend ?? "none")}{kv("STT model", s.speech_to_text.model)}{kv("STT tested here", s.speech_to_text.tested ? "yes" : "not tested")}{s.speech_to_text.reason && kv("STT note", s.speech_to_text.reason)}</dl></Card>
          </div>

          <Card className="p-5"><SectionTitle title="Qualcomm Snapdragon integration" hint="Each stage is reported separately so nothing is overstated." />
            <ol className="space-y-3">{s.qualcomm_stages.map((st) => (
              <li key={st.stage} className="flex gap-3"><span className="mt-0.5">{stageIcon[st.state] ?? stageIcon.not_detected}</span><div><div className="text-sm font-semibold">{st.stage}</div><div className="text-sm text-muted">{st.note}</div></div></li>))}</ol>
            <div className="mt-4"><Banner kind="warn" title="Pending Snapdragon verification">No NPU execution or benchmark has been verified. Follow docs/snapdragon-test-checklist.md on a Snapdragon-powered PC.</Banner></div></Card>
        </div>)}
    </>
  );
}
