"""
NoOpReasoner — backend determinístico para tests y modo offline.

Devuelve un eco estructurado del prompt. Útil para:

    - Suites pytest que no pueden alcanzar Ollama
    - CI sin GPU/IA local
    - Modo "explica sin llamar a la red" durante demos

NO consume tokens. NO hace red. NO requiere modelos.
"""

from __future__ import annotations

import hashlib
from typing import Any, Mapping, Optional

from .. import Reasoner, ReasonerResponse


class NoOpReasoner(Reasoner):
    name = "noop"
    default_model = "noop"

    def __init__(self, config: Mapping[str, Any]):
        super().__init__(config)
        # Permite a los tests fijar la respuesta exacta.
        self._canned: Optional[str] = (
            self.config.get("canned_response")
            or self.config.get("response")
            or None
        )

    def complete(self, prompt: str, *, context: Optional[str] = None) -> str:
        if self._canned is not None:
            return str(self._canned)

        h = hashlib.sha1(
            (prompt + (context or "")).encode("utf-8")
        ).hexdigest()[:12]

        ctx_line = f"[ctx:{len(context)}c] " if context else ""
        head = prompt.strip().splitlines()[0][:120] if prompt.strip() else ""
        return (
            f"[NOOP-REASONER hash={h}] {ctx_line}{head}\n"
            f"(este texto reemplaza la respuesta del LLM en modo offline)"
        )

    def complete_detailed(
        self, prompt: str, *, context: Optional[str] = None
    ) -> ReasonerResponse:
        return ReasonerResponse(
            text=self.complete(prompt, context=context),
            backend=self.name,
            model=self.model,
            latency_ms=0,
            fallback_used=False,
        )

    def health(self) -> bool:
        return True


__all__ = ["NoOpReasoner"]
