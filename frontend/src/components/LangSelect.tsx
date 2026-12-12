import { useApp } from "../lib/store";
import type { Lang } from "../lib/types";

const OPTIONS: [Lang, string][] = [["en", "English"], ["hi", "हिन्दी"], ["te", "తెలుగు"], ["ur", "اردو"]];
export function LangSelect({ id = "lang" }: { id?: string }) {
  const { lang, setLang } = useApp();
  return (
    <div className="flex items-center gap-2 text-sm">
      <label htmlFor={id} className="text-muted">Explanation language</label>
      <select id={id} value={lang} onChange={(e) => setLang(e.target.value as Lang)}
        className="rounded-xl border border-line bg-surface2 px-2.5 py-1.5 text-sm outline-none focus:border-brand">
        {OPTIONS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select>
    </div>
  );
}
