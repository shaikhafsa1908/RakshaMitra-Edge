import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { Lang } from "./types";

type Theme = "dark" | "light";
interface Toast { id: number; kind: "success" | "error" | "info"; text: string }
interface AppState {
  theme: Theme; setTheme: (t: Theme) => void;
  lang: Lang; setLang: (l: Lang) => void;
  name: string; setName: (n: string) => void;
  toasts: Toast[]; notify: (kind: Toast["kind"], text: string) => void; dismiss: (id: number) => void;
}

const Ctx = createContext<AppState | null>(null);

function read(key: string, fallback: string): string {
  try { return localStorage.getItem(key) ?? fallback; } catch { return fallback; }
}
function write(key: string, value: string) {
  try { localStorage.setItem(key, value); } catch { /* storage unavailable: keep in memory only */ }
}

export function AppProvider({ children }: { children: ReactNode }) {
  const [theme, setThemeState] = useState<Theme>(() => (read("rm.theme", "dark") === "light" ? "light" : "dark"));
  const [lang, setLangState] = useState<Lang>(() => { const l = read("rm.lang", "en"); return (["en", "hi", "te", "ur"].includes(l) ? l : "en") as Lang; });
  const [name, setNameState] = useState<string>(() => read("rm.name", ""));
  const [toasts, setToasts] = useState<Toast[]>([]);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
    document.documentElement.style.colorScheme = theme;
  }, [theme]);

  const dismiss = useCallback((id: number) => setToasts((t) => t.filter((x) => x.id !== id)), []);
  const notify = useCallback((kind: Toast["kind"], text: string) => {
    const id = Date.now() + Math.random();
    setToasts((t) => [...t.slice(-3), { id, kind, text }]);
    setTimeout(() => dismiss(id), 5000);
  }, [dismiss]);

  const value = useMemo<AppState>(() => ({
    theme, setTheme: (t) => { setThemeState(t); write("rm.theme", t); },
    lang, setLang: (l) => { setLangState(l); write("rm.lang", l); },
    name, setName: (n) => { const v = n.slice(0, 40); setNameState(v); write("rm.name", v); },
    toasts, notify, dismiss,
  }), [theme, lang, name, toasts, notify, dismiss]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useApp(): AppState {
  const c = useContext(Ctx);
  if (!c) throw new Error("useApp must be used inside AppProvider");
  return c;
}
