"""
hades_core.reasoner — Interfaz abstracta para razonar con un LLM.

Un `Reasoner` toma un prompt (+ contexto opcional) y devuelve texto.
Tres backends shipped:

    - OllamaReasoner   (default, compat con hades_local/pro actuales)
    - ClaudeReasoner   (opt-in, para Pro Enterprise futuro)
    - NoOpReasoner     (stub determinístico, ideal para tests sin red)

La factory `get_reasoner(config)` resuelve el backend a partir de la
sección `reasoner` del `Config`. Tanto Free como Pro usarán siempre la
misma API:

    >>> r = get_reasoner(cfg.reasoner)
    >>> r.complete("Analiza el host 192.168.1.1 con puerto 22 abierto")
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional


class ReasonerError(RuntimeError):
    """Fallos de comunicación / timeout / backend desconocido."""


@dataclass
class ReasonerResponse:
    """Respuesta tipada para tests y telemetría."""
    text: str
    backend: str
    model: str
    latency_ms: Optional[int] = None
    fallback_used: bool = False


class Reasoner(ABC):
    """Contrato común de un backend de razonamiento."""

    name: str = "base"
    default_model: str = ""

    def __init__(self, config: Mapping[str, Any]):
        self.config = dict(config or {})
        self.model = str(self.config.get("model") or self.default_model)
        self.fallback_model = self.config.get("fallback_model") or None
        self.timeout = int(self.config.get("timeout") or 180)
        self.max_tokens = int(self.config.get("max_tokens") or 1200)
        self.temperature = float(self.config.get("temperature") or 0.3)

    @abstractmethod
    def complete(self, prompt: str, *, context: Optional[str] = None) -> str:
        """Devuelve la respuesta del modelo como string. Lanza ReasonerError."""

    def complete_detailed(
        self, prompt: str, *, context: Optional[str] = None
    ) -> ReasonerResponse:
        """Envoltorio por defecto. Backends pueden overridear para telemetría."""
        text = self.complete(prompt, context=context)
        return ReasonerResponse(
            text=text,
            backend=self.name,
            model=self.model,
            latency_ms=None,
            fallback_used=False,
        )

    def health(self) -> bool:
        """Override por backend si puede hacer ping. Por defecto True (asumido)."""
        return True


# ---- factory --------------------------------------------------------------

def get_reasoner(config: Mapping[str, Any]) -> Reasoner:
    """Resuelve un backend a partir de `config['backend']`.

    Soporta: "ollama" (default), "claude", "noop".
    """
    backend = str((config or {}).get("backend", "ollama")).lower()
    # Import local para no cargar dependencias opcionales si no se usan.
    if backend == "ollama":
        from .backends.ollama import OllamaReasoner
        return OllamaReasoner(config)
    if backend == "claude":
        from .backends.claude import ClaudeReasoner
        return ClaudeReasoner(config)
    if backend in ("noop", "stub", "fake", "test"):
        from .backends.noop import NoOpReasoner
        return NoOpReasoner(config)
    raise ReasonerError(f"Backend de reasoner desconocido: {backend!r}")


__all__ = [
    "Reasoner",
    "ReasonerError",
    "ReasonerResponse",
    "get_reasoner",
]
