# Privacy

Project owner: **HAFSA SHAIK**

## What is processed and where
- Detection, masking, OCR (Tesseract) and speech-to-text all run on the machine hosting the backend.
- No code path sends submitted content to a remote service. The Qualcomm provider refuses any non-loopback URL (tested).
- The link scanner never opens or resolves a URL and consults no reputation database.
- "Local" here is a property of the code, verified by tests and review. It is **not** an independent network audit. Do not describe the
  app as "fully offline" unless you have verified that for your own deployment (e.g. with a firewall or packet capture).
- If you set `RM_LOCAL_FILES_ONLY=false`, the Transformers provider may download model files from the internet. Model files only, never your content.
  This is off by default.

## What is stored (SQLite, `backend/data/`)
Masked text, risk score / level / category, evidence, explanation, provider used, timestamps. Sensitive values are replaced
(`[REDACTED_OTP]`, `[REDACTED_PASSWORD]`, `[REDACTED_CARD]` (Luhn-valid), `[REDACTED_CVV]`, `[REDACTED_PIN]`, `[REDACTED_ID_NUMBER]`).
URL parameters with sensitive names (password, token, otp ...) are masked.

## What is not stored
Uploaded screenshots and audio (processed in memory; the audio temp file is deleted immediately), unmasked secrets, request bodies in logs.

## Logging
One line per request: method, path (no query string), status, duration. Uvicorn's access log is disabled because it prints query strings. Tested.

## Your controls
Delete one analysis, delete demo records, clear all history (Privacy Center and History page). Optional `RM_HISTORY_RETENTION_DAYS`.
Browser-side settings (theme, language, display name) live in `localStorage` only.

## What depends on the provider
| Provider | Model | Where it runs |
|---|---|---|
| mock | none | no model; templates |
| transformers | Qwen3-4B-Instruct-2507 | local PyTorch (requires you to install it and have the weights cached) |
| qualcomm | via GenieX server | a server on this machine; NPU use is not verified by this app |

## Limits of redaction
Redaction is pattern-based. Unusual formats can be missed. Do not rely on it as a guarantee, and avoid submitting real secrets.
