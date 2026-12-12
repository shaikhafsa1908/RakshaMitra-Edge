import { Link } from "react-router-dom";
import { Area, AreaChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Activity, FileAudio, FlaskConical, Image as ImageIcon, Link2, MessageSquareWarning, ShieldAlert, ShieldCheck, TrendingUp } from "lucide-react";
import { api } from "../lib/api";
import { timeAgo, typeLabel } from "../lib/format";
import { useApp } from "../lib/store";
import { useAsync } from "../lib/useAsync";
import { ProviderStrip } from "../components/ProviderStrip";
import { Banner, Button, Card, EmptyState, Pill, RiskBadge, SectionTitle, Spinner } from "../components/ui/ui";

export const RISK_COLOR = { low: "rgb(var(--ok))", medium: "rgb(var(--warn))", high: "rgb(var(--danger))" } as const;

function Stat({ icon, label, value, hint }: { icon: React.ReactNode; label: string; value: string | number; hint?: string }) {
  return (
    <Card className="p-4"><div className="flex items-center gap-3"><div className="grid h-10 w-10 place-items-center rounded-xl bg-surface2 text-brand">{icon}</div>
      <div><div className="text-2xl font-bold leading-none">{value}</div><div className="mt-1 text-xs text-muted">{label}</div></div></div>{hint && <p className="mt-2 text-xs text-muted">{hint}</p>}</Card>
  );
}

export default function Overview() {
  const { name, notify } = useApp();
  const stats = useAsync(() => api.stats(false), []);
  const sys = useAsync(() => api.systemStatus(), []);
  const s = stats.data;

  async function loadDemo() {
    try { const r = await api.loadDemo(); notify("success", r.loaded ? `Loaded ${r.loaded} fictional demo records. They are labeled “Demo” and excluded from your statistics.` : "Demo records are already loaded."); }
    catch (e) { notify("error", e instanceof Error ? e.message : "Could not load demo records."); }
  }
  const trend = (s?.trend_daily ?? []).map((p) => ({ ...p, label: p.period.slice(5) }));
  const dist = (s?.risk_distribution ?? []).filter((d) => d.count > 0);
  const active = sys.data?.providers.find((p) => p.name === sys.data?.active_provider);

  return (
    <>
      <div className="mb-6 rounded-xl2 border border-line p-6 md:p-8" style={{ background: "linear-gradient(135deg, rgb(var(--violet)/0.18), rgb(var(--brand)/0.14))" }}>
        <p className="text-sm text-muted">{name ? `Welcome back, ${name}` : "Welcome"}</p>
        <h1 className="mt-1 text-3xl font-bold tracking-tight md:text-4xl">Your Digital Safety. <span className="grad-text">Powered by Private AI.</span></h1>
        <p className="mt-2 max-w-2xl text-muted">Check suspicious messages, links, screenshots and voice recordings. Every warning shows its evidence, and nothing leaves this device.</p>
        <div className="mt-4 flex flex-wrap gap-2">
          <Link to="/message"><Button><MessageSquareWarning className="h-4 w-4" aria-hidden />Check a message</Button></Link>
          <Link to="/link"><Button variant="secondary"><Link2 className="h-4 w-4" aria-hidden />Scan a link</Button></Link>
          <Link to="/screenshot"><Button variant="secondary"><ImageIcon className="h-4 w-4" aria-hidden />Screenshot</Button></Link>
          <Link to="/voice"><Button variant="secondary"><FileAudio className="h-4 w-4" aria-hidden />Voice</Button></Link>
        </div>
        <div className="mt-4"><ProviderStrip /></div>
      </div>

      {stats.loading && !s && <Spinner />}
      {stats.error && <Banner kind="error" title="Could not load statistics" action={<Button size="sm" variant="secondary" onClick={() => void stats.reload()}>Retry</Button>}>{stats.error}</Banner>}

      {s && s.total === 0 && (
        <Card className="mb-6"><EmptyState icon={<ShieldCheck className="h-6 w-6" />} title="No analyses yet"
          text="Your dashboard fills with real statistics as you analyze content. To preview the product first, you can load clearly-labeled fictional demo records."
          action={<div className="flex flex-wrap gap-2"><Link to="/message"><Button>Analyze your first message</Button></Link><Button variant="secondary" onClick={loadDemo}><FlaskConical className="h-4 w-4" aria-hidden />Load demo records</Button></div>} /></Card>
      )}

      {s && (
        <>
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
            <Stat icon={<Activity className="h-5 w-5" />} label="Total analyses" value={s.total} />
            <Stat icon={<ShieldAlert className="h-5 w-5" />} label="High-risk detections" value={s.high_risk} />
            <Stat icon={<TrendingUp className="h-5 w-5" />} label="Average risk score" value={s.average_score ?? "–"} hint={s.total ? undefined : "Appears after your first analysis"} />
            <Stat icon={<ShieldCheck className="h-5 w-5" />} label="Low-risk results" value={s.low_risk} hint="Low risk is not a guarantee of safety" />
          </div>

          <div className="mt-6 grid gap-6 lg:grid-cols-3">
            <Card className="p-5 lg:col-span-2"><SectionTitle title="Analyses over the last 14 days" hint="Counted from your stored analyses (UTC days)." />
              <div className="h-56" role="img" aria-label="Area chart of analyses per day">
                <ResponsiveContainer width="100%" height="100%"><AreaChart data={trend} margin={{ left: -20, right: 8, top: 5 }}>
                  <defs><linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="rgb(var(--brand))" stopOpacity={0.5} /><stop offset="100%" stopColor="rgb(var(--brand))" stopOpacity={0} /></linearGradient></defs>
                  <CartesianGrid stroke="rgb(var(--line))" vertical={false} /><XAxis dataKey="label" tick={{ fill: "rgb(var(--muted))", fontSize: 11 }} interval={1} /><YAxis allowDecimals={false} tick={{ fill: "rgb(var(--muted))", fontSize: 11 }} />
                  <Tooltip contentStyle={{ background: "rgb(var(--surface))", border: "1px solid rgb(var(--line))", borderRadius: 12 }} />
                  <Area type="monotone" dataKey="total" name="Analyses" stroke="rgb(var(--brand))" fill="url(#gt)" strokeWidth={2} />
                  <Area type="monotone" dataKey="high" name="High risk" stroke="rgb(var(--danger))" fill="transparent" strokeWidth={2} />
                </AreaChart></ResponsiveContainer></div></Card>
            <Card className="p-5"><SectionTitle title="Risk distribution" />
              {dist.length === 0 ? <p className="py-10 text-center text-sm text-muted">No data yet</p> : (
                <><div className="h-44" role="img" aria-label="Risk distribution chart"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={dist} dataKey="count" nameKey="level" innerRadius={42} outerRadius={68} paddingAngle={3} stroke="none">
                  {dist.map((d) => <Cell key={d.level} fill={RISK_COLOR[d.level]} />)}</Pie><Tooltip contentStyle={{ background: "rgb(var(--surface))", border: "1px solid rgb(var(--line))", borderRadius: 12 }} /></PieChart></ResponsiveContainer></div>
                  <ul className="mt-2 space-y-1 text-sm">{s.risk_distribution.map((d) => <li key={d.level} className="flex items-center justify-between"><RiskBadge level={d.level} /><b>{d.count}</b></li>)}</ul></>)}
            </Card>
          </div>

          <div className="mt-6 grid gap-6 lg:grid-cols-3">
            <Card className="p-5 lg:col-span-2"><SectionTitle title="Recent activity" action={<Link to="/history" className="text-sm text-brand hover:underline">View all</Link>} />
              {s.recent.length === 0 ? <p className="py-6 text-center text-sm text-muted">Nothing analyzed yet.</p> : (
                <ul className="divide-y divide-line">{s.recent.map((a) => (
                  <li key={a.id}><Link to={`/history?open=${a.id}`} className="flex items-center gap-3 py-2.5 hover:bg-surface2/60 rounded-lg px-2 -mx-2">
                    <RiskBadge level={a.risk_level} score={a.risk_score} /><span className="min-w-0 flex-1 truncate text-sm">{a.content_preview}</span>
                    <Pill>{typeLabel[a.input_type]}</Pill><span className="hidden text-xs text-muted sm:block">{timeAgo(a.created_at)}</span></Link></li>))}</ul>)}</Card>
            <div className="space-y-6">
              <Card className="p-5"><SectionTitle title="Recent alerts" />
                {s.recent_high_risk.length === 0 ? <p className="text-sm text-muted">No high-risk analyses.</p> :
                  <ul className="space-y-2">{s.recent_high_risk.slice(0, 3).map((a) => <li key={a.id} className="rounded-xl border border-danger/30 bg-danger/5 p-2.5 text-sm"><div className="font-medium">{a.category_label}</div><div className="truncate text-xs text-muted">{a.content_preview}</div></li>)}</ul>}</Card>
              <Card className="p-5"><SectionTitle title="AI provider" />
                {active ? <div className="space-y-1 text-sm"><div className="flex items-center justify-between"><span className="text-muted">Active</span><b>{active.name}</b></div>
                  <div className="flex items-center justify-between"><span className="text-muted">Status</span><span className="text-right">{active.state}</span></div>
                  <div className="flex items-center justify-between"><span className="text-muted">AI model running</span><b>{active.ai_model_in_use && active.available ? "Yes" : "No"}</b></div>
                  <Link to="/settings" className="mt-2 inline-block text-brand hover:underline">Technical details</Link></div> : <Spinner label="Checking…" />}</Card>
            </div>
          </div>
        </>
      )}
    </>
  );
}
