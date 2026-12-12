# Architecture

Project owner: **HAFSA SHAIK**

## Workflow

```
User input (message / link / screenshot / audio)
   -> extraction      (OCR for images, local speech-to-text for audio; editable by the user)
   -> masking         (OTP, password, PIN, CVV, card and ID numbers replaced before storage or model use)
   -> deterministic rules engine  -> evidence list + risk score + risk level
   -> AI explanation  (optional, validated; template fallback)
   -> stored result   (masked text only)
   -> UI: evidence, explanation, recommended actions, things to avoid, limitations
```

## The key design rule

**The rules engine alone produces the risk score.** An AI provider receives the finished score and evidence and may only
explain them. `providers/base.py::parse_ai_output` rejects a model response if it
- is not valid JSON of the exact schema (extra fields such as `risk_score` are forbidden),
- references an evidence id the rules engine did not produce, or
- states a risk score different from the real one.

On any rejection, or if the provider is unavailable, the app falls back to template text and says so in the UI and in reports.

## Components

| Layer | Path | Notes |
|---|---|---|
| API | `backend/app/api` | FastAPI routes, Pydantic schemas |
| Detection | `backend/app/detection` | `message_rules.py`, `url_rules.py`, scoring in `types.py` (noisy-OR of rule weights) |
| Providers | `backend/app/providers` | `mock`, `transformers_provider`, `qualcomm`, `registry` (fallback chain), `device` |
| Services | `backend/app/services` | orchestration, OCR, STT, uploads validation, stats, reports, assistant, i18n |
| Storage | `backend/app/db` | SQLAlchemy + SQLite, masked content only |
| UI | `frontend/src` | React, TypeScript, Vite, Tailwind, Recharts, Framer Motion dependency, Lucide |

## Scoring

Each matched rule has a weight (0-0.95). Combined score = `1 - prod(1 - w)` scaled to 0-100. Levels: Low < 30, Medium 30-64, High >= 65.
Weights are hand-set heuristics, not trained or calibrated on data. See `known-limitations.md`.

## Message rules
OTP / password / PIN requests (negation-aware, so "do not share your OTP" notices are not flagged), UPI collect tricks, remote-access apps,
prize scams, threats, urgency, KYC warnings, payment/fee requests, job scams, delivery scams, secrecy requests, family-emergency scripts,
impersonation, generic greetings, click-to-verify prompts. Links inside a message are analyzed too (at 70% weight).

## URL rules
IP / decimal-IP hosts, shorteners, punycode and mixed-script homographs, userinfo (`@`) tricks, brand-as-subdomain, brand names on unrelated
domains, look-alike spellings (digit substitution, edit distance 1), unusual ports, encoded structure, risky TLDs, many subdomains / hyphens,
credential and payment wording, sensitive parameter names, redirect parameters, missing HTTPS, very long URLs. The link is **never fetched**;
no reputation service is consulted.

## Provider states
`mock` (template text, no model) -> `transformers` (local Qwen3-4B-Instruct-2507 via PyTorch) -> `qualcomm` (client of a local GenieX server).
Selected by `RM_AI_PROVIDER`. Status is read live from each provider; see `snapdragon.md` for what is and is not verified.
