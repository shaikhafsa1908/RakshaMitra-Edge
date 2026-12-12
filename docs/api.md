# API reference

Interactive docs: start the backend and open `http://127.0.0.1:8000/docs` (Swagger UI) or `/redoc`.
Errors are JSON: `{"error": {"code": "...", "message": "..."}}`. Submitted values are never echoed in error messages.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Liveness |
| GET | `/api/system/status` | Providers, device, OCR, STT, Qualcomm stages, limits |
| GET | `/api/privacy/status` | Processing location, stored counts, retention, what is stored / not stored |
| POST | `/api/analyze/message` | `{text, language, source_type}` -> analysis |
| POST | `/api/analyze/url` | `{url, language}` -> analysis (link not opened) |
| POST | `/api/extract/screenshot` | multipart `file` -> OCR text (not stored) |
| POST | `/api/analyze/screenshot` | multipart `file` -> OCR + analysis |
| POST | `/api/extract/audio` | multipart `file` -> local transcript (not stored) |
| POST | `/api/analyze/audio` | multipart `file` (+ optional `transcript`) -> analysis |
| POST | `/api/assistant` | `{question, language, analysis_id?}` -> answer + honest source label |
| GET | `/api/history` | Filters: `search, level, input_type, category, source, limit, offset` |
| GET / DELETE | `/api/history/{id}` | Read / delete one |
| DELETE | `/api/history?scope=all\|user\|demo` | Clear history |
| GET | `/api/stats?include_demo=` | Dashboard and trend data (computed from stored rows) |
| GET | `/api/analyses/{id}/report?format=md\|json` | Downloadable report (masked) |
| GET | `/api/export/history.csv` | CSV export (formula-injection safe) |
| POST | `/api/demo/load` | Insert fictional demo records (marked `source=demo`) |

Status codes: 200 ok, 404 not found, 413 file too large, 415 unsupported file type, 422 invalid input, 503 OCR / speech-to-text unavailable.
