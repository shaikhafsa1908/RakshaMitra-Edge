"""Local Hugging Face Transformers provider (default model: Qwen3-4B-Instruct-2507).

Heavy dependencies (transformers, torch) are optional and imported lazily. By default the provider
runs with local_files_only=True so it never downloads a model or contacts the internet.

STATUS: code path is unit-tested only with an injected fake generator. Real model inference has
NOT been executed in the build environment (no model weights / torch installed).
"""
from __future__ import annotations

import importlib.util
import threading
import time
from typing import Callable

from ..core.config import Settings
from .base import (AIExplanation, AIProvider, ExplainInput, ProviderError, ProviderStatus, ProviderUnavailable,
                   parse_ai_output)
from .prompt import build_answer_messages, build_explain_messages

Generator = Callable[[list[dict], int], str]


class TransformersProvider(AIProvider):
    name = "transformers"

    def __init__(self, settings: Settings, generator: Generator | None = None):
        self._s = settings
        self._generator = generator  # injected only by tests
        self._tok = None
        self._model = None
        self._lock = threading.Lock()
        self._last_latency: float | None = None
        self._cached: bool | None = None

    # ---- availability -------------------------------------------------------------------
    def _missing(self) -> list[str]:
        return [m for m in ("transformers", "torch") if importlib.util.find_spec(m) is None]

    def _model_cached(self) -> bool:
        if self._cached is not None:
            return self._cached
        if not self._s.local_files_only:
            self._cached = True
            return True
        try:
            from huggingface_hub import snapshot_download
            snapshot_download(self._s.local_llm_model, local_files_only=True)
            self._cached = True
        except Exception:
            self._cached = False
        return self._cached

    def status(self) -> ProviderStatus:
        runtime = "PyTorch + Transformers (CPU/GPU as available)"
        base = dict(name=self.name, kind="local-transformers", ai_model_in_use=True,
                    model_name=self._s.local_llm_model, runtime=runtime,
                    processing_location="on this device", cloud_processing=False)
        if self._generator is not None:
            return ProviderStatus(configured=True, available=True, state="Test generator injected",
                                  model_loaded=True, **base)
        missing = self._missing()
        if missing:
            return ProviderStatus(configured=True, available=False, state="Not available",
                                  reason="Missing Python packages: " + ", ".join(missing) + " (see requirements-ai.txt)",
                                  model_loaded=False, latency_note="Not tested", **base)
        if not self._model_cached():
            return ProviderStatus(configured=True, available=False, state="Not available",
                                  reason="Model not found in the local cache and RM_LOCAL_FILES_ONLY=true (no download allowed).",
                                  model_loaded=False, latency_note="Not tested", **base)
        loaded = self._model is not None
        return ProviderStatus(
            configured=True, available=True,
            state="Model loaded" if loaded else "Available - model loads on first use",
            model_loaded=loaded, last_latency_ms=self._last_latency,
            latency_note="Measured on this device" if self._last_latency is not None else "Not measured yet",
            details={"local_files_only": self._s.local_files_only}, **base)

    # ---- inference ----------------------------------------------------------------------
    def _load(self):
        with self._lock:
            if self._model is not None:
                return
            try:
                from transformers import AutoModelForCausalLM, AutoTokenizer
                kw = {"local_files_only": self._s.local_files_only}
                self._tok = AutoTokenizer.from_pretrained(self._s.local_llm_model, **kw)
                dm = {"device_map": "auto"} if importlib.util.find_spec("accelerate") else {}
                self._model = AutoModelForCausalLM.from_pretrained(self._s.local_llm_model, torch_dtype="auto", **kw, **dm)
            except Exception as exc:  # message intentionally generic: never echo user content
                raise ProviderUnavailable(f"Could not load local model ({type(exc).__name__}).") from None

    def _chat(self, messages: list[dict], max_new_tokens: int) -> str:
        if self._generator is not None:
            return self._generator(messages, max_new_tokens)
        if self._missing():
            raise ProviderUnavailable("transformers/torch are not installed.")
        if not self._model_cached():
            raise ProviderUnavailable("Model is not in the local cache.")
        self._load()
        try:
            prompt = self._tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            inputs = self._tok([prompt], return_tensors="pt").to(self._model.device)
            out = self._model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
            new_tokens = out[0][inputs["input_ids"].shape[1]:]
            return self._tok.decode(new_tokens, skip_special_tokens=True)
        except Exception as exc:
            raise ProviderError(f"Model inference failed ({type(exc).__name__}).") from None

    def explain(self, data: ExplainInput) -> AIExplanation:
        start = time.perf_counter()
        raw = self._chat(build_explain_messages(data), 450)
        self._last_latency = round((time.perf_counter() - start) * 1000, 1)
        return parse_ai_output(raw, {e.rule_id for e in data.evidence}, data.risk_score)

    def answer(self, question: str, language: str, context: str) -> str | None:
        start = time.perf_counter()
        text = self._chat(build_answer_messages(question, language, context), 300).strip()
        self._last_latency = round((time.perf_counter() - start) * 1000, 1)
        if not text:
            raise ProviderError("Model returned an empty answer.")
        return text
