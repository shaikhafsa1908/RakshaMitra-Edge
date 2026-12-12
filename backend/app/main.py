"""RakshaMitra Edge API. Project owner: HAFSA SHAIK."""
from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from .api.routes import router
from .core.config import BASE_DIR, get_settings
from .db.session import init_db, purge_expired
from .detection import InvalidURL
from .services.analysis_service import InputError
from .services.uploads import UploadError

log = logging.getLogger("rakshamitra")


def _error(code: str, message: str, status: int, **extra) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message, **extra}})


@asynccontextmanager
async def lifespan(app: FastAPI):
    s = get_settings()
    logging.basicConfig(level=getattr(logging, s.log_level.upper(), logging.INFO),
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    # uvicorn's access log prints full URLs including query strings (e.g. search terms). Our own middleware
    # logs path-only, so the access log is disabled to avoid leaking user-entered values.
    logging.getLogger("uvicorn.access").disabled = True
    init_db()
    purged = purge_expired(s.history_retention_days)
    log.info("RakshaMitra Edge %s started (provider=%s, retention_purged=%d)", s.version, s.ai_provider, purged)
    yield


def create_app() -> FastAPI:
    s = get_settings()
    app = FastAPI(title="RakshaMitra Edge API", version=s.version, lifespan=lifespan,
                  description="Privacy-first, explainable scam screening. Project owner: HAFSA SHAIK. "
                              "Scores come from a deterministic rules engine; AI only explains.")
    app.add_middleware(CORSMiddleware, allow_origins=s.cors_origin_list, allow_methods=["GET", "POST", "DELETE"],
                       allow_headers=["Content-Type"], allow_credentials=False)

    @app.middleware("http")
    async def secure_logging_and_headers(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        # Log method, PATH ONLY (no query string, no body) and status. Never log submitted content.
        log.info("%s %s -> %d (%.0f ms)", request.method, request.url.path, response.status_code,
                 (time.perf_counter() - start) * 1000)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        # Report which fields failed, never echo submitted values.
        fields = [{"field": ".".join(str(p) for p in e.get("loc", []) if p != "body"), "problem": e.get("type", "invalid")}
                  for e in exc.errors()]
        return _error("invalid_request", "The request was not valid.", 422, fields=fields)

    @app.exception_handler(InputError)
    async def input_handler(request: Request, exc: InputError):
        return _error("invalid_input", str(exc), 422)

    @app.exception_handler(InvalidURL)
    async def url_handler(request: Request, exc: InvalidURL):
        return _error("invalid_url", str(exc), 422)

    @app.exception_handler(UploadError)
    async def upload_handler(request: Request, exc: UploadError):
        return _error(exc.code, exc.message, exc.status)

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(request: Request, exc: StarletteHTTPException):
        code = {404: "not_found", 405: "method_not_allowed"}.get(exc.status_code, "http_error")
        return _error(code, str(exc.detail), exc.status_code)

    @app.exception_handler(Exception)
    async def unhandled(request: Request, exc: Exception):
        log.error("Unhandled %s on %s", type(exc).__name__, request.url.path)  # type only: no content, no traceback args
        return _error("internal_error", "Something went wrong. Your content was not shared externally.", 500)

    app.include_router(router)

    dist = BASE_DIR.parent / "frontend" / "dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
    return app


app = create_app()
