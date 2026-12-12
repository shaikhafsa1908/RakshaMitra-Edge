import type { Analysis } from "../lib/types";

export const analysis = (over: Partial<Analysis> = {}): Analysis => ({
  id: "abc123def456", created_at: "2026-12-01T10:00:00+00:00", input_type: "message", source: "user",
  content_preview: "Share your OTP now", risk_score: 82, risk_level: "high", category: "otp_theft",
  category_label: "OTP / verification code theft", provider_used: "mock", ai_generated: false,
  content_masked: "Share your OTP [REDACTED_OTP]", confidence: "moderate", explanation: "Heuristic explanation text.",
  evidence: [{ rule_id: "msg_otp_request", category: "otp_theft", label: "Request to share an OTP", detail: "Never share OTPs.", excerpt: "Share your OTP", weight: 0.7, source: "message" }],
  recommended_actions: ["Do not share the code."], things_to_avoid: ["Do not read out an OTP."], limitations: ["This is a rule-based screening aid."],
  extra: {}, language: "en",
  ai: { summary: "Looks risky.", explanation: "It asks for an OTP.", notes: { msg_otp_request: "Asks for an OTP." }, generated_by_model: false, provider_requested: "mock", provider_used: "mock", fallback_used: false, fallback_reason: "", label: "Template explanation - no AI model was used. The risk score comes from the rules engine." },
  processing: { cloud: false, location: "on this device", latency_ms: null, latency_note: "No model inference was run" },
  ...over,
});

export const emptyStats = {
  include_demo: false, total: 0, high_risk: 0, medium_risk: 0, low_risk: 0, average_score: null, by_type: {},
  risk_distribution: [{ level: "low", count: 0 }, { level: "medium", count: 0 }, { level: "high", count: 0 }],
  categories: [], trend_daily: [], trend_weekly: [], trend_monthly: [], recent: [], recent_high_risk: [], demo_records_present: false,
};
export const privacy = {
  active_provider: "mock", provider_state: "Active - template explanations (no AI model is running)", ai_model_in_use: false, local_processing: true,
  cloud_processing: false, content_leaves_device: false, explanation: "No code path sends content to a remote service.", model_downloads_allowed: false,
  stored_analysis_count: 2, demo_record_count: 0, retention: "Records are kept until you delete them.", stored: ["Masked text"], not_stored: ["Uploaded files"],
  redaction: { enabled: true, covers: ["OTP", "password"] }, ocr_processing: "on this device (Tesseract)", stt_processing: "unavailable", cors_origins: [],
};
