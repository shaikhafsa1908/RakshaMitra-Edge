# Testing

## How to run
```powershell
# backend (from backend/, venv active)
python -m pytest -rs
# frontend (from frontend/)
npm test
npm run typecheck
```

## Results of the last run in the build environment (Linux x86-64, Python 3.13, Node 22)
| Suite | Passed | Failed | Skipped |
|---|---|---|---|
| Backend (pytest) | 126 | 0 | 0 |
| Frontend (vitest) | 32 | 0 | 0 |
| TypeScript typecheck | clean | | |
| Production build | succeeds | | |

Tesseract was installed in that environment, so the OCR test ran for real. The test for "speech-to-text unavailable" ran because no
speech package was installed; it would be skipped (and reported as skipped, not passed) on a machine that has one.

## Browser end-to-end check (manual script with Playwright against the running app)
Verified: all 11 routes load; message, link, screenshot (real OCR of a generated image) and voice (manual-transcript path) flows;
history search/open/delete; clear-all; assistant in Telugu; quiz; theme toggle; mobile menu and no horizontal overflow at 390 px;
sidebar active state. The only browser console errors were the expected 422 (unsafe link) and 503 (speech unavailable) responses.
This script is not part of the committed automated suite.

## NOT tested
| Item | Why |
|---|---|
| Real LLM inference (Transformers) | torch, transformers and weights not installed. Only an injected fake generator is tested |
| Real speech-to-text | no Whisper backend installed. Only the fallback path is tested |
| Qualcomm provider against a real GenieX server | needs Snapdragon hardware; only a fake HTTP opener is tested |
| NPU execution, latency, benchmarks | requires Snapdragon hardware |
| Windows 11 / Windows on Snapdragon behaviour | built and tested on Linux only |
| Hindi / Telugu / Urdu text quality | translations not reviewed by native speakers |
| Detection accuracy on real-world data | no labeled dataset was used; rule weights are not calibrated |
| Screen-reader / full accessibility audit | only semantic markup and labels were checked |
