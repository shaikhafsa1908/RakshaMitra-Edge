import { useState } from "react";
import { CheckCircle2, ChevronDown, Lightbulb, RotateCcw, XCircle } from "lucide-react";
import clsx from "clsx";
import { QUIZ, TOPICS } from "../lib/learn";
import { Banner, Button, Card, PageHeader, SectionTitle } from "../components/ui/ui";

export default function Learn() {
  const [open, setOpen] = useState<string | null>("otp");
  const [i, setI] = useState(0); const [picked, setPicked] = useState<number | null>(null); const [score, setScore] = useState(0); const [done, setDone] = useState(false);
  const q = QUIZ[i];
  function choose(n: number) { if (picked !== null) return; setPicked(n); if (n === q.answer) setScore((s) => s + 1); }
  function next() { if (i + 1 >= QUIZ.length) setDone(true); else { setI(i + 1); setPicked(null); } }
  function restart() { setI(0); setPicked(null); setScore(0); setDone(false); }
  return (
    <>
      <PageHeader title="Learn & Protect" subtitle="Short guides on common scams, with fictional examples, warning signs and what to do. Examples are invented and contain no real people or accounts." />
      <div className="grid gap-6 lg:grid-cols-5">
        <div className="space-y-3 lg:col-span-3">
          {TOPICS.map((t) => {
            const isOpen = open === t.id;
            return (
              <Card key={t.id} className="overflow-hidden">
                <h2><button className="flex w-full items-center justify-between gap-3 p-4 text-left font-semibold" aria-expanded={isOpen} aria-controls={`t-${t.id}`} onClick={() => setOpen(isOpen ? null : t.id)}>
                  {t.title}<ChevronDown className={clsx("h-5 w-5 shrink-0 transition", isOpen && "rotate-180")} aria-hidden /></button></h2>
                {isOpen && (
                  <div id={`t-${t.id}`} className="space-y-4 border-t border-line p-4 text-sm">
                    <p>{t.summary}</p>
                    {t.flags.length > 0 && <div><h3 className="mb-1 font-semibold text-warn">Warning signs</h3><ul className="list-disc space-y-1 pl-5">{t.flags.map((f) => <li key={f}>{f}</li>)}</ul></div>}
                    {t.example && <div className="rounded-xl border border-line bg-surface2 p-3"><div className="mb-1 text-xs font-semibold uppercase tracking-wide text-muted">Example</div><p className="font-mono text-xs leading-5">{t.example}</p></div>}
                    <div><h3 className="mb-1 font-semibold text-ok">What to do</h3><ol className="list-decimal space-y-1 pl-5">{t.steps.map((s) => <li key={s}>{s}</li>)}</ol></div>
                  </div>)}
              </Card>);
          })}
        </div>
        <div className="lg:col-span-2">
          <Card className="sticky top-20 p-5">
            <SectionTitle title="Test yourself" hint={done ? undefined : `Question ${i + 1} of ${QUIZ.length}`} />
            {done ? (
              <div className="text-center"><p className="text-4xl font-bold">{score}/{QUIZ.length}</p><p className="mt-1 text-sm text-muted">{score === QUIZ.length ? "Excellent. You know the main warning signs." : "Review the guides on the left and try again."}</p>
                <Button className="mt-4" variant="secondary" onClick={restart}><RotateCcw className="h-4 w-4" aria-hidden />Try again</Button></div>
            ) : (
              <div>
                <p className="font-medium" id="qtext">{q.q}</p>
                <div className="mt-3 space-y-2" role="group" aria-labelledby="qtext">
                  {q.options.map((o, n) => {
                    const state = picked === null ? "idle" : n === q.answer ? "right" : n === picked ? "wrong" : "idle";
                    return <button key={o} onClick={() => choose(n)} disabled={picked !== null} aria-pressed={picked === n}
                      className={clsx("flex w-full items-start gap-2 rounded-xl border p-3 text-left text-sm transition", state === "idle" && "border-line hover:border-brand/60", state === "right" && "border-ok bg-ok/10", state === "wrong" && "border-danger bg-danger/10")}>
                      {state === "right" ? <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-ok" aria-label="Correct" /> : state === "wrong" ? <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-danger" aria-label="Incorrect" /> : <span className="mt-0.5 h-4 w-4 shrink-0 rounded-full border border-line" aria-hidden />}{o}</button>;
                  })}
                </div>
                {picked !== null && <div className="mt-3"><Banner kind={picked === q.answer ? "success" : "warn"} title={picked === q.answer ? "Correct" : "Not quite"}>{q.why}</Banner><Button className="mt-3" onClick={next}>{i + 1 >= QUIZ.length ? "See score" : "Next question"}</Button></div>}
              </div>)}
          </Card>
          <Card className="mt-6 p-5"><div className="flex gap-3"><Lightbulb className="h-5 w-5 shrink-0 text-warn" aria-hidden /><div className="text-sm"><b>Golden rules</b><ul className="mt-1 list-disc space-y-1 pl-5 text-muted"><li>Never share OTPs, PINs or passwords.</li><li>Pause when you feel rushed.</li><li>Verify through a number or app you look up yourself.</li></ul></div></div></Card>
        </div>
      </div>
    </>
  );
}
