# RakshaMitra Edge

**Your Digital Safety. Powered by Private AI.**
Project owner: **HAFSA SHAIK** · Planned repository: `github.com/shaikhafsa1908/rakshamitra-edge` (not yet published)

RakshaMitra Edge is a privacy-first scam-screening assistant. It examines suspicious messages, links, screenshots and voice recordings on
your own computer, shows the **evidence** behind each warning, and suggests safer next steps. It is designed for Snapdragon-powered Windows PCs.

> It is a heuristic screening aid. It never promises to detect every scam and never labels content definitely safe or definitely fraudulent.

## Problem
Scams that steal OTPs, UPI PINs and passwords arrive through SMS, chat apps, email, links and phone calls. Existing checkers often give an unexplained
verdict and may upload your private content to a server.

## Solution
- A **deterministic rules engine** computes the risk score and lists the exact evidence.
- An optional **local AI model** only explains that evidence in plain language (English, Hindi, Telugu, Urdu). It cannot change the score; invalid output is rejected and template text is used instead.
- Sensitive values are **masked** before anything is stored.

## Features
| Area | What works |
|---|---|
| Message Guardian | OTP / password / UPI / remote-access / prize / job / delivery / threat / KYC / impersonation patterns; negation-aware |
| Link Scanner | Shorteners, IP hosts, punycode, look-alikes, `@` tricks, odd ports, encoding, credential/payment wording. **Never opens the link** |
| Screenshot Analyzer | Drag-and-drop, preview, local OCR (Tesseract), editable text, analysis |
| Voice Analyzer | Upload, playback, waveform, local transcription *if installed*, editable transcript, analysis |
| AI Safety Assistant | Multilingual knowledge-base answers; local model rephrases only when configured |
| Dashboard / Threat Intelligence / History | Real statistics from stored records, trends, filters, search, CSV and per-analysis reports |
| Privacy Center | Provider, local/cloud status, counts, retention, delete one / demo / all |
| Learn & Protect | Guides, fictional examples, quiz |
| Settings | Theme, language, and a live technical panel (providers, device, OCR, STT, Qualcomm stages) |

## Architecture
`input -> extraction -> masking -> deterministic rules -> risk score -> AI/template explanation -> result -> safer action`. Details: [docs/architecture.md](docs/architecture.md).

## Technology
Backend: Python, FastAPI, Pydantic, SQLAlchemy + SQLite, pytest. Frontend: React 18, TypeScript, Vite, Tailwind CSS, Recharts, Framer Motion, Lucide, Vitest.
OCR: Tesseract. Optional AI: Transformers (Qwen3-4B-Instruct-2507), faster-whisper, Qualcomm GenieX server.

## Install and run on Windows (PowerShell)
Prerequisites: Python 3.11+, Node.js 20+, optionally Tesseract OCR on `PATH`.
```powershell
cd HafsaShaik_RakshaMitra_Edge\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

cd ..\frontend
npm install
npm run build

cd ..\backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000. (Or run `scripts\run-windows.ps1` after the first-time install.) Linux/macOS: use `source .venv/bin/activate`.
Development with hot reload: backend as above plus `npm run dev` in `frontend` and open http://localhost:5173.

## Run the tests
```powershell
cd backend ; python -m pytest -rs
cd ..\frontend ; npm test ; npm run typecheck
```
Latest results and what is untested: [docs/testing.md](docs/testing.md).

## AI provider configuration
Copy `.env.example` to `backend\.env`. `RM_AI_PROVIDER` = `mock` (default, no model, template explanations), `transformers` (local Qwen3-4B via PyTorch)
or `qualcomm` (local GenieX server). If a provider is unavailable or returns invalid output the app falls back to templates and says so.

## Snapdragon deployment status
Designed for Snapdragon; GenieX client **implemented but unverified**; **NPU execution pending Snapdragon verification**; **no benchmarks measured**.
See [docs/snapdragon.md](docs/snapdragon.md) and the on-device [checklist](docs/snapdragon-test-checklist.md).

## Known limitations
See [docs/known-limitations.md](docs/known-limitations.md). Highlights: heuristic and uncalibrated, English-first rules, local LLM/Whisper not executed in the build environment, tested on Linux only.

## Screenshots
Not yet added to the repository. Capture them from the running app and place them in `docs/screenshots/`.

## Documentation
[Architecture](docs/architecture.md) · [API](docs/api.md) · [Privacy](docs/privacy.md) · [Testing](docs/testing.md) · [Snapdragon](docs/snapdragon.md) · [Checklist](docs/snapdragon-test-checklist.md) · [Deployment](docs/deployment.md) · [Demo script](docs/competition-demo.md) · [Presentation outline](docs/presentation-outline.md) · [Limitations](docs/known-limitations.md)

## License
No license has been chosen yet. Choose one before publishing.
