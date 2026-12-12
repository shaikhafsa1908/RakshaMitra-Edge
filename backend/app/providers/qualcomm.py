"""Qualcomm provider: client for a GenieX local server running on the same machine.

What is VERIFIED (from Qualcomm public documentation, see docs/snapdragon.md):
  * GenieX is Qualcomm's on-device generative-AI runtime (developer preview) with a CLI, Python API and an
    OpenAI-compatible local server (`geniex serve`, default http://127.0.0.1:18181/v1) on Windows ARM64.
  * Qualcomm AI Hub lists Qwen3-4B-Instruct-2507 for Snapdragon X Elite / X Plus / X2 Elite.

What is NOT verified (no Snapdragon hardware in the build environment):
  * That this client works end-to-end against a real GenieX server.
  * That inference runs on the NPU. This client cannot observe the accelerator; NPU execution must be
    confirmed on the device using docs/snapdragon-test-checklist.md.

Privacy guard: only loopback URLs are accepted, so prompts can never be sent to a remote host.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from ..core.config import Settings
from .base import (AIExplanation, AIProvider, ExplainInput, ProviderError, ProviderStatus, ProviderUnavailable,
                   parse_ai_output)
from .device import device_info
from .prompt import build_answer_messages, build_explain_messages

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
_THINK = re.compile(r"<think>[\s\S]*?</think>", re.I)


def is_loopback_url(url: str) -> bool:
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return parts.scheme in {"http", "https"} and (parts.hostname or "") in LOOPBACK_HOSTS


class QualcommProvider(AIProvider):
    name = "qualcomm"

    def __init__(self, settings: Settings, opener=None):
        self._s = settings
        self._open = opener or urllib.request.urlopen
        self._last_latency: float | None = None
        self._base = settings.qualcomm_geniex_url.rstrip("/")

    def _request(self, path: str, payload: dict | None = None, timeout: float = 60.0) -> dict:
        if not is_loopback_url(self._base):
            raise ProviderUnavailable("Refusing non-loopback GenieX URL: content must stay on this device.")
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(self._base + path, data=data,
                                     headers={"Content-Type": "application/json"} if data else {})
        try:
            with self._open(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError:
            raise ProviderUnavailable("GenieX local server is not reachable (start it with `geniex serve`).") from None
        except (TimeoutError, OSError):
            raise ProviderUnavailable("GenieX local server did not respond in time.") from None
        except json.JSONDecodeError:
            raise ProviderError("GenieX server returned a non-JSON response.") from None

    def status(self) -> ProviderStatus:
        info = device_info()
        base = dict(name=self.name, kind="qualcomm", ai_model_in_use=True, model_name=self._s.qualcomm_model,
                    runtime="GenieX local server (OpenAI-compatible API)", processing_location="on this device",
                    cloud_processing=False)
        details = {
            "integration": "client implemented; not tested against a real GenieX server",
            "npu_execution": "Not verified - pending Snapdragon verification",
            "benchmark": "Not measured",
            "geniex_url": self._base,
            "device": info,
        }
        if not is_loopback_url(self._base):
            return ProviderStatus(configured=True, available=False, state="Not available",
                                  reason="Configured URL is not a loopback address; refused to protect privacy.",
                                  details=details, latency_note="Not tested", **base)
        try:
            models = self._request("/models", timeout=1.5)
            listed = [m.get("id") for m in models.get("data", []) if isinstance(m, dict)]
        except ProviderError as exc:
            return ProviderStatus(configured=True, available=False, state="Not available", reason=str(exc),
                                  details=details, latency_note="Not tested", **base)
        details["server_models"] = listed[:10]
        details["configured_model_listed"] = self._s.qualcomm_model in listed
        return ProviderStatus(
            configured=True, available=True,
            state="GenieX server reachable (NPU execution not verified by this app)",
            model_loaded=bool(details["configured_model_listed"]), last_latency_ms=self._last_latency,
            latency_note="Measured on this device (end-to-end request time)" if self._last_latency is not None else "Not measured yet",
            details=details, **base)

    def _chat(self, messages: list[dict], max_tokens: int) -> str:
        start = time.perf_counter()
        resp = self._request("/chat/completions", {"model": self._s.qualcomm_model, "messages": messages,
                                                  "temperature": 0, "max_tokens": max_tokens})
        self._last_latency = round((time.perf_counter() - start) * 1000, 1)
        try:
            text = resp["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise ProviderError("Unexpected response shape from GenieX server.") from None
        return _THINK.sub("", text or "").strip()

    def explain(self, data: ExplainInput) -> AIExplanation:
        raw = self._chat(build_explain_messages(data), 450)
        return parse_ai_output(raw, {e.rule_id for e in data.evidence}, data.risk_score)

    def answer(self, question: str, language: str, context: str) -> str | None:
        text = self._chat(build_answer_messages(question, language, context), 300)
        if not text:
            raise ProviderError("GenieX returned an empty answer.")
        return text
