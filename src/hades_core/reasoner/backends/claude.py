"""
ClaudeReasoner — backend opcional para Pro Enterprise futuro.

NO es activo por defecto. Sólo se usa si:

    config["backend"] == "claude"

y existe la variable de entorno HADES_CLAUDE_API_KEY (NUNCA leemos la key
desde YAML — secretos sólo via env, regla de hades_core.config).

Si la dependencia opcional `anthropic` no está instalada, lanza un error
claro al construirse, sin romper el resto del paquete.
"""

from __future__ import annotations

import os
import time
from typing import Any, Mapping, Optional

from .. import Reasoner, ReasonerError, ReasonerResponse


class ClaudeReasoner(Reasoner):
    name = "claude"
    default_model = "claude-sonnet-4-6"

    def __init__(self, config: Mapping[str, Any]):
        super().__init__(config)

        try:
            import anthropic  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise ReasonerError(
                "Backend 'claude' requiere `pip install anthropic` "
                "(extra `hades-core[claude]`)."
            ) from exc
        self._anthropic = anthropic

        api_key = os.environ.get("HADES_CLAUDE_API_KEY") or os.environ.get(
            "ANTHROPIC_API_KEY"
        )
        if not api_key:
            raise ReasonerError(
                "Falta HADES_CLAUDE_API_KEY (o ANTHROPIC_API_KEY) en el "
                "entorno. Las API keys nunca se leen de YAML."
            )
        self._client = anthropic.Anthropic(api_key=api_key)

    def complete(self, prompt: str, *, context: Optional[str] = None) -> str:
        return self.complete_detailed(prompt, context=context).text

    def complete_detailed(
        self, prompt: str, *, context: Optional[str] = None
    ) -> ReasonerResponse:
        messages = []
        if context:
            messages.append({"role": "user", "content": context})
        messages.append({"role": "user", "content": prompt})

        start = time.monotonic()
        try:
            resp = self._client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=messages,
            )
        except Exception as exc:
            raise ReasonerError(f"Claude API falló: {exc}") from exc

        # Ensamble robusto del texto: Anthropic devuelve content blocks.
        text_parts = []
        for block in getattr(resp, "content", []) or []:
            t = getattr(block, "text", None)
            if t:
                text_parts.append(t)
        text = "\n".join(text_parts).strip()

        return ReasonerResponse(
            text=text,
            backend=self.name,
            model=self.model,
            latency_ms=int((time.monotonic() - start) * 1000),
            fallback_used=False,
        )

    def health(self) -> bool:
        # Una llamada de health real costaría tokens — devolvemos True si el
        # cliente fue construido (la key existe).
        return True


__all__ = ["ClaudeReasoner"]
