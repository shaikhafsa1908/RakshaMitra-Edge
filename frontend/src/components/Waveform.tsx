import { useEffect, useRef, useState } from "react";

/** Decodes the audio locally with the Web Audio API and draws a peak waveform. Nothing is uploaded. */
export function Waveform({ file }: { file: File }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const [state, setState] = useState<"loading" | "ok" | "unsupported">("loading");
  useEffect(() => {
    let cancelled = false; setState("loading");
    (async () => {
      try {
        const AC = (window as any).AudioContext || (window as any).webkitAudioContext;
        if (!AC) throw new Error("no audio context");
        const ctx = new AC();
        const buf = await ctx.decodeAudioData(await file.arrayBuffer());
        ctx.close?.();
        if (cancelled || !ref.current) return;
        const c = ref.current, g = c.getContext("2d"); if (!g) throw new Error("no canvas");
        const w = c.width, h = c.height, data = buf.getChannelData(0), step = Math.max(1, Math.floor(data.length / w));
        g.clearRect(0, 0, w, h);
        const style = getComputedStyle(document.documentElement).getPropertyValue("--brand").trim().split(/\s+/).join(",");
        g.fillStyle = `rgb(${style || "82,156,255"})`;
        for (let x = 0; x < w; x++) {
          let min = 1, max = -1;
          for (let i = 0; i < step; i++) { const v = data[x * step + i] ?? 0; if (v < min) min = v; if (v > max) max = v; }
          const y1 = ((1 + min) / 2) * h, y2 = ((1 + max) / 2) * h;
          g.fillRect(x, y1, 1, Math.max(1, y2 - y1));
        }
        setState("ok");
      } catch { if (!cancelled) setState("unsupported"); }
    })();
    return () => { cancelled = true; };
  }, [file]);
  return (
    <div>
      <canvas ref={ref} width={640} height={80} className="w-full rounded-xl border border-line bg-surface2" role="img" aria-label="Audio waveform" />
      {state === "loading" && <p className="mt-1 text-xs text-muted">Drawing waveform…</p>}
      {state === "unsupported" && <p className="mt-1 text-xs text-muted">Waveform preview is not available for this file in this browser. Playback and analysis still work.</p>}
    </div>
  );
}
