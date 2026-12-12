export type RiskLevel = "low" | "medium" | "high";
export type Lang = "en" | "hi" | "te" | "ur";
export type InputType = "message" | "url" | "screenshot" | "voice";

export interface Evidence { rule_id: string; category: string; label: string; detail: string; excerpt: string; weight: number; source: string }
export interface AiBlock {
  summary: string; explanation: string; notes: Record<string, string>; generated_by_model: boolean;
  provider_requested: string; provider_used: string; fallback_used: boolean; fallback_reason: string; label: string;
}
export interface Analysis {
  id: string; created_at: string; input_type: InputType; source: "user" | "demo"; content_preview: string;
  risk_score: number; risk_level: RiskLevel; category: string; category_label: string;
  provider_used: string; ai_generated: boolean;
  content_masked?: string; confidence?: string; explanation?: string; evidence?: Evidence[];
  recommended_actions?: string[]; things_to_avoid?: string[]; limitations?: string[];
  extra?: Record<string, any>; language?: Lang; ai?: AiBlock;
  processing?: { cloud: boolean; location: string; latency_ms: number | null; latency_note: string };
}
export interface HistoryPage { items: Analysis[]; total: number; limit: number; offset: number }
export interface TrendPoint { period: string; total: number; high: number }
export interface Stats {
  include_demo: boolean; total: number; high_risk: number; medium_risk: number; low_risk: number; average_score: number | null;
  by_type: Record<string, number>; risk_distribution: { level: RiskLevel; count: number }[];
  categories: { category: string; label: string; count: number }[];
  trend_daily: TrendPoint[]; trend_weekly: TrendPoint[]; trend_monthly: TrendPoint[];
  recent: Analysis[]; recent_high_risk: Analysis[]; demo_records_present: boolean;
}
export interface ProviderStatus {
  name: string; kind: string; configured: boolean; available: boolean; state: string; reason: string;
  ai_model_in_use: boolean; model_name: string | null; model_loaded: boolean; runtime: string | null;
  processing_location: string; cloud_processing: boolean; last_latency_ms: number | null; latency_note: string;
  details: Record<string, any>;
}
export interface SystemStatus {
  app: { name: string; version: string; owner: string }; active_provider: string; providers: ProviderStatus[];
  device: Record<string, any>; ocr: Record<string, any>; speech_to_text: Record<string, any>;
  qualcomm_stages: { stage: string; state: string; note: string }[];
  limits: { max_text_chars: number; max_image_mb: number; max_audio_mb: number }; languages: Record<Lang, string>;
}
export interface PrivacyStatus {
  active_provider: string; provider_state: string; ai_model_in_use: boolean; local_processing: boolean;
  cloud_processing: boolean; content_leaves_device: boolean; explanation: string; model_downloads_allowed: boolean;
  stored_analysis_count: number; demo_record_count: number; retention: string; stored: string[]; not_stored: string[];
  redaction: { enabled: boolean; covers: string[] }; ocr_processing: string; stt_processing: string; cors_origins: string[];
}
export interface AssistantAnswer { answer: string; language: Lang; topic: string; source: string; ai_generated: boolean; provider_used: string; fallback_reason: string; label: string }
