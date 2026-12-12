"""Provider selection with a guaranteed safe fallback to the template provider."""
from __future__ import annotations

import logging
from dataclasses import dataclass

from ..core.config import Settings, get_settings
from .base import AIExplanation, AIProvider, ExplainInput, ProviderError, ProviderStatus
from .mock import MockProvider
from .qualcomm import QualcommProvider
from .transformers_provider import TransformersProvider

log = logging.getLogger("rakshamitra.providers")

PROVIDER_NAMES = ("mock", "transformers", "qualcomm")
_cache: dict[str, AIProvider] = {}


@dataclass
class ExplainMeta:
    provider_requested: str
    provider_used: str
    fallback_used: bool
    fallback_reason: str
    ai_generated: bool
    latency_ms: float | None
    cloud_processing: bool = False


def reset_providers() -> None:
    _cache.clear()


def build_provider(name: str, settings: Settings | None = None) -> AIProvider:
    s = settings or get_settings()
    if name == "transformers":
        return TransformersProvider(s)
    if name == "qualcomm":
        return QualcommProvider(s)
    return MockProvider()


def get_provider(name: str | None = None, settings: Settings | None = None) -> AIProvider:
    s = settings or get_settings()
    key = name or s.ai_provider
    if key not in PROVIDER_NAMES:
        key = "mock"
    if key not in _cache:
        _cache[key] = build_provider(key, s)
    return _cache[key]


def set_provider(name: str, provider: AIProvider) -> None:
    """Test hook / explicit injection."""
    _cache[name] = provider


def all_statuses(settings: Settings | None = None) -> list[ProviderStatus]:
    return [get_provider(n, settings).status() for n in PROVIDER_NAMES]


def explain_with_fallback(data: ExplainInput, settings: Settings | None = None) -> tuple[AIExplanation, ExplainMeta]:
    s = settings or get_settings()
    requested = s.ai_provider if s.ai_provider in PROVIDER_NAMES else "mock"
    provider = get_provider(requested, s)
    if requested != "mock":
        try:
            result = provider.explain(data)
            latency = provider.last_latency_ms
            return result, ExplainMeta(requested, requested, False, "", True, latency)
        except ProviderError as exc:
            reason = str(exc)[:200]
            log.warning("Provider %s failed (%s); using template fallback", requested, type(exc).__name__)
            fallback = get_provider("mock", s).explain(data)
            return fallback, ExplainMeta(requested, "mock", True, reason, False, None)
    return provider.explain(data), ExplainMeta("mock", "mock", False, "", False, None)
