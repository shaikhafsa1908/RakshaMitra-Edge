# Deployment (local, single machine)

## Windows (PowerShell)
```powershell
# 1. Backend
cd HafsaShaik_RakshaMitra_Edge\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope Process Bypass
pip install -r requirements.txt
copy ..\.env.example .env             # optional; defaults work

# 2. Frontend build (needs Node 20+)
cd ..\frontend
npm install
npm run build

# 3. Run (serves API and UI on one port)
cd ..\backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000
```
Development mode with hot reload: run the backend as above and `npm run dev` in `frontend\` (UI on http://localhost:5173, API proxied).

## Optional components
- **OCR:** install Tesseract (Windows build from UB Mannheim) and add it to `PATH`. Extra languages need their traineddata files; set `RM_OCR_LANGS=eng+hin+tel+urd`.
- **Local LLM:** `pip install -r requirements-ai.txt`, pre-download the model into the Hugging Face cache, set `RM_AI_PROVIDER=transformers`.
  Qwen3-4B needs several GB of RAM/VRAM; speed on CPU may be slow. Not tested in the build environment.
- **Speech-to-text:** `pip install faster-whisper`; set `RM_STT_BACKEND=faster-whisper`. Not tested in the build environment.
- **Qualcomm:** see `snapdragon.md` and `snapdragon-test-checklist.md`.

## Security notes
Bind to `127.0.0.1` (default above). There is no authentication, so do **not** expose the port to a network.
`RM_CORS_ORIGINS` lists the browser origins allowed to call the API.
