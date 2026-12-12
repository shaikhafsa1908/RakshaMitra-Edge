import { Cpu, Lock, ShieldCheck } from "lucide-react";
import { api } from "../lib/api";
import { useAsync } from "../lib/useAsync";
import { Pill } from "./ui/ui";

/** Always-visible honest indicator of which provider is active and where content is processed. */
export function ProviderStrip() {
  const { data } = useAsync(() => api.privacyStatus(), []);
  if (!data) return null;
  return (
    <div className="flex flex-wrap items-center gap-2 text-xs" data-testid="provider-strip">
      <Pill tone={data.ai_model_in_use ? "brand" : "neutral"}><Cpu className="h-3 w-3" aria-hidden />Provider: {data.active_provider}{data.ai_model_in_use ? "" : " (template, no AI model)"}</Pill>
      <Pill tone="ok"><Lock className="h-3 w-3" aria-hidden />Processed on this device</Pill>
      <Pill tone={data.cloud_processing ? "danger" : "ok"}><ShieldCheck className="h-3 w-3" aria-hidden />Cloud: {data.cloud_processing ? "yes" : "no"}</Pill>
    </div>
  );
}
