import { useState } from "react";
import { Link } from "react-router-dom";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Download, FlaskConical, Radar } from "lucide-react";
import { api } from "../lib/api";
import { timeAgo } from "../lib/format";
import { useApp } from "../lib/store";
import { useAsync } from "../lib/useAsync";
import { Banner, Button, Card, EmptyState, PageHeader, Pill, RiskBadge, SectionTitle, Spinner } from "../components/ui/ui";

type Range = "daily" | "weekly" | "monthly";
export default function Threats() {
  const { notify } = useApp();
  const [demo, setDemo] = useState(false); const [range, setRange] = useState<Range>("weekly");
  const { data: s, loading, error, reload } = useAsync(() => api.stats(demo), [demo]);
  const series = s ? (range === "daily" ? s.trend_daily : range === "weekly" ? s.trend_weekly : s.trend_monthly) : [];
  const tip = { background: "rgb(var(--surface))", border: "1px solid rgb(var(--line))", borderRadius: 12 };
  const axis = { fill: "rgb(var(--muted))", fontSize: 11 };
  return (
    <>
      <PageHeader title="Threat Intelligence" subtitle="Analytics computed only from analyses stored on this device. This is your personal pattern history, not a global threat feed." action={
        <div className="flex flex-wrap gap-2"><a href={api.csvUrl(demo)} download><Button variant="secondary" size="sm" type="button"><Download className="h-4 w-4" aria-hidden />Download CSV</Button></a>
          <label className="flex items-center gap-2 rounded-xl border border-line px-3 py-1.5 text-sm"><input type="checkbox" checked={demo} onChange={(e) => setDemo(e.target.checked)} />Include demo records</label></div>} />
      {demo && <div className="mb-4"><Banner kind="warn" title="Demo records included">Fictional demo data is mixed into these charts. Turn this off to see only your own analyses.</Banner></div>}
      {loading && !s && <Spinner />}
      {error && <Banner kind="error" action={<Button size="sm" variant="secondary" onClick={() => void reload()}>Retry</Button>}>{error}</Banner>}
      {s && s.total === 0 && <Card><EmptyState icon={<Radar className="h-6 w-6" />} title="No data to analyze yet" text="Run a few analyses and your categories and trends will appear here."
        action={<div className="flex gap-2"><Link to="/message"><Button>Analyze a message</Button></Link><Button variant="secondary" onClick={async () => { try { await api.loadDemo(); setDemo(true); notify("success", "Demo records loaded and included."); await reload(); } catch (e) { notify("error", e instanceof Error ? e.message : "Failed"); } }}><FlaskConical className="h-4 w-4" aria-hidden />Load demo records</Button></div>} /></Card>}
      {s && s.total > 0 && (
        <div className="space-y-6">
          <div className="grid gap-6 lg:grid-cols-2">
            <Card className="p-5"><SectionTitle title="Detection categories" hint="Most frequent top categories in your history." />
              {s.categories.length === 0 ? <p className="py-8 text-center text-sm text-muted">No categories detected yet.</p> :
                <div className="h-64" role="img" aria-label="Bar chart of detection categories"><ResponsiveContainer width="100%" height="100%"><BarChart data={s.categories} layout="vertical" margin={{ left: 10, right: 10 }}>
                  <CartesianGrid stroke="rgb(var(--line))" horizontal={false} /><XAxis type="number" allowDecimals={false} tick={axis} /><YAxis type="category" dataKey="label" width={140} tick={axis} /><Tooltip contentStyle={tip} />
                  <Bar dataKey="count" name="Analyses" fill="rgb(var(--violet))" radius={[0, 6, 6, 0]} /></BarChart></ResponsiveContainer></div>}</Card>
            <Card className="p-5"><SectionTitle title="Trend" action={<div className="flex gap-1" role="group" aria-label="Trend range">{(["daily", "weekly", "monthly"] as Range[]).map((r) => <Button key={r} size="sm" variant={range === r ? "primary" : "ghost"} onClick={() => setRange(r)} aria-pressed={range === r}>{r[0].toUpperCase() + r.slice(1)}</Button>)}</div>} />
              <div className="h-64" role="img" aria-label={`${range} trend line chart`}><ResponsiveContainer width="100%" height="100%"><LineChart data={series} margin={{ left: -20, right: 8 }}>
                <CartesianGrid stroke="rgb(var(--line))" vertical={false} /><XAxis dataKey="period" tick={axis} tickFormatter={(v: string) => v.slice(range === "monthly" ? 2 : 5)} /><YAxis allowDecimals={false} tick={axis} /><Tooltip contentStyle={tip} /><Legend />
                <Line type="monotone" dataKey="total" name="All analyses" stroke="rgb(var(--brand))" strokeWidth={2} dot={false} /><Line type="monotone" dataKey="high" name="High risk" stroke="rgb(var(--danger))" strokeWidth={2} dot={false} /></LineChart></ResponsiveContainer></div></Card>
          </div>
          <Card className="p-5"><SectionTitle title="Recent suspicious patterns" hint="Latest high-risk analyses (masked)." action={<Link to="/history?" className="text-sm text-brand hover:underline">Open history to filter and search</Link>} />
            {s.recent_high_risk.length === 0 ? <p className="text-sm text-muted">No high-risk analyses yet.</p> : (
              <ul className="divide-y divide-line">{s.recent_high_risk.map((a) => (
                <li key={a.id}><Link to={`/history?open=${a.id}`} className="flex flex-wrap items-center gap-3 py-2.5 hover:bg-surface2/60 rounded-lg px-2 -mx-2"><RiskBadge level={a.risk_level} score={a.risk_score} /><Pill tone="brand">{a.category_label}</Pill>
                  <span className="min-w-0 flex-1 truncate text-sm">{a.content_preview}</span><span className="text-xs text-muted">{timeAgo(a.created_at)}</span></Link></li>))}</ul>)}</Card>
        </div>)}
    </>
  );
}
