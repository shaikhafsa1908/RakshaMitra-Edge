
import type {
  Analysis,
  AssistantAnswer,
  HistoryPage,
  Lang,
  PrivacyStatus,
  Stats,
  SystemStatus,
} from "./types";

export class ApiError extends Error {
  code: string;
  status: number;

  constructor(code: string, message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
  }
}

// Backend URL configured through VITE_API_URL.
const API_BASE_URL = (import.meta.env.VITE_API_URL ?? "").replace(/\/+$/, "");

const apiPath = (path: string) => `${API_BASE_URL}${path}`;

async function request<T>(
  path: string,
  init?: RequestInit
): Promise<T> {
  let res: Response;

  try {
    res = await fetch(apiPath(path), init);
  } catch {
    throw new ApiError(
      "network",
      "Cannot reach the RakshaMitra backend. Please check your internet connection or backend service.",
      0
    );
  }

  if (!res.ok) {
    let code = "http_error";
    let message = `Request failed (${res.status}).`;

    try {
      const data = await res.json();

      if (data?.error) {
        code = data.error.code ?? code;
        message = data.error.message ?? message;
      }
    } catch {
      // Response was not JSON.
    }

    throw new ApiError(code, message, res.status);
  }

  return (await res.json()) as T;
}

const json = (body: unknown): RequestInit => ({
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify(body),
});

export const api = {
  systemStatus: () =>
    request<SystemStatus>("/api/system/status"),

  privacyStatus: () =>
    request<PrivacyStatus>("/api/privacy/status"),

  stats: (includeDemo = false) =>
    request<Stats>(`/api/stats?include_demo=${includeDemo}`),

  analyzeMessage: (text: string, language: Lang) =>
    request<Analysis>(
      "/api/analyze/message",
      json({ text, language })
    ),

  analyzeUrl: (url: string, language: Lang) =>
    request<Analysis>(
      "/api/analyze/url",
      json({ url, language })
    ),

  extractScreenshot: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);

    return request<{
      text: string;
      languages: string[];
      warning: string;
      characters: number;
    }>("/api/extract/screenshot", {
      method: "POST",
      body: formData,
    });
  },

  extractAudio: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);

    return request<{
      text: string;
      language: string | null;
      backend: string;
      latency_ms: number;
      note: string;
    }>("/api/extract/audio", {
      method: "POST",
      body: formData,
    });
  },

  analyzeExtracted: (
    text: string,
    kind: "screenshot" | "voice",
    language: Lang
  ) =>
    request<Analysis>(
      "/api/analyze/message",
      json({
        text,
        language,
        source_type: kind,
      })
    ),

  assistant: (
    question: string,
    language: Lang,
    analysisId?: string
  ) =>
    request<AssistantAnswer>(
      "/api/assistant",
      json({
        question,
        language,
        analysis_id: analysisId ?? null,
      })
    ),

  history: (
    params: Record<string, string | number | undefined>
  ) => {
    const query = new URLSearchParams();

    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== "") {
        query.set(key, String(value));
      }
    });

    return request<HistoryPage>(`/api/history?${query}`);
  },

  analysis: (id: string) =>
    request<Analysis>(`/api/history/${id}`),

  deleteOne: (id: string) =>
    request<{ deleted: number }>(`/api/history/${id}`, {
      method: "DELETE",
    }),

  clear: (scope: "all" | "user" | "demo" = "all") =>
    request<{ deleted: number }>(`/api/history?scope=${scope}`, {
      method: "DELETE",
    }),

  loadDemo: () =>
    request<{ loaded: number; already_present: number }>(
      "/api/demo/load",
      { method: "POST" }
    ),

  reportUrl: (
    id: string,
    format: "md" | "json" = "md"
  ) =>
    apiPath(`/api/analyses/${id}/report?format=${format}`),

  csvUrl: (includeDemo = false) =>
    apiPath(`/api/export/history.csv?include_demo=${includeDemo}`),
};

