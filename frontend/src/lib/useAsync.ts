import { useCallback, useEffect, useRef, useState } from "react";

export function useAsync<T>(fn: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const alive = useRef(true);
  const run = useCallback(async () => {
    setLoading(true); setError(null);
    try { const r = await fn(); if (alive.current) setData(r); }
    catch (e) { if (alive.current) setError(e instanceof Error ? e.message : "Something went wrong."); }
    finally { if (alive.current) setLoading(false); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  useEffect(() => { alive.current = true; void run(); return () => { alive.current = false; }; }, [run]);
  return { data, error, loading, reload: run, setData };
}
