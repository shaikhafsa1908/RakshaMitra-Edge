# Snapdragon target-device verification checklist

Run on the HP Snapdragon PC. Record each result (pass / fail / notes). Until a line is checked with evidence, it is **unverified**.

## A. Device
- [ ] A1. Settings > System > About: record device model, processor name, RAM, Windows version.
- [ ] A2. Confirm Windows is ARM64 (`systeminfo` shows "ARM64-based PC"). Evidence: ______
- [ ] A3. Task Manager > Performance shows an **NPU** entry. Evidence (screenshot): ______

## B. App on Windows ARM64
- [ ] B1. Python 3.11+ ARM64 or x64 (emulated) installed; note which: ______
- [ ] B2. `pip install -r backend\requirements.txt` succeeds (note any wheel problems, e.g. Pillow, pydantic-core).
- [ ] B3. Tesseract installed (UB Mannheim build) and `tesseract --version` works. Screenshot OCR test passes.
- [ ] B4. `python -m pytest` in `backend\` - record passed / failed / skipped: ______
- [ ] B5. `npm install && npm run build && npm test` in `frontend\` - record results: ______
- [ ] B6. App starts; `http://127.0.0.1:8000` loads; all 11 pages open.

## C. GenieX / Qualcomm runtime
- [ ] C1. Install GenieX from Qualcomm's official release page; `geniex --help` works. Version: ______
- [ ] C2. `geniex pull ai-hub-models/Qwen3-4B-Instruct-2507` succeeds (needs internet once; note size and time).
- [ ] C3. `geniex infer ai-hub-models/Qwen3-4B-Instruct-2507` answers a prompt. **While it runs, watch the Task Manager NPU graph. Screenshot it.**
- [ ] C4. `geniex serve` starts; `curl http://127.0.0.1:18181/v1/models` lists the model (record the exact id; update `RM_QUALCOMM_MODEL` if it differs).
- [ ] C5. `set RM_AI_PROVIDER=qualcomm` then start the backend. Settings page: provider state shows "GenieX server reachable"; "Model loaded" = detected.
- [ ] C6. Analyze a fictional message. Result shows "AI-generated explanation via 'qualcomm'". Confirm JSON validation did not fall back (no "fallback" text).
- [ ] C7. Confirm NPU activity during C6 in Task Manager. Only if visible may you write "NPU execution verified". Evidence: ______
- [ ] C8. Disconnect the network and repeat C6. Works? ______ (This is the only way to claim offline operation for the analysis path.)
- [ ] C9. Stop `geniex serve` and analyze again: app must fall back to template text and say so.

## D. Measurements (only measured values may be published)
- [ ] D1. Record per-request latency shown in the UI for 10 analyses: ______ (report median and range, with device and settings).
- [ ] D2. Optionally compare `RM_AI_PROVIDER=transformers` on the same device. Note it is CPU/GPU, not NPU.

## E. Speech (optional)
- [ ] E1. `pip install faster-whisper` (check ARM64 wheel availability). Transcribe a short fictional recording. Record latency.
- [ ] E2. A Qualcomm Whisper NPU path is **not implemented**; do not claim it.

## F. Before the demo
- [ ] F1. Clear history; load demo records only if you label them as demo.
- [ ] F2. Rehearse once on battery and once on mains power.
