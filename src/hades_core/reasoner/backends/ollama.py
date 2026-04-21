"""
OllamaReasoner — backend por defecto.

Compatible con los flags actuales de hades_local.py y hades_pro.py:

    OLLAMA_URL     → config["url"]
    HADES_MODEL    → config["model"]
    FALLBACK_MODEL → config["fallback_model"]
    OLLAMA_TIMEOUT → config["timeout"]

Usa `urllib` (stdlib) para evitar una dependencia de `requests` y no romper
el `single-file` spirit de Free/Pro. Retries 2x con backoff antes de caer al
fallback_model.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any, Mapping, Optional

from .. import Reasoner, ReasonerError, ReasonerResponse


class OllamaReasoner(Reasoner):
    name = "ollama"
    default_model = "HADES-AUTO"

    def __init__(self, config: Mapping[str, Any]):
        super().__init__(config)
        self.url = str(
            self.config.get("url") or "http://localhost:11434/api/generate"
        )
        self.retries = int(self.config.get("retries") or 2)

    # ---- API pública ------------------------------------------------------

    def complete(self, prompt: str, *, context: Optional[str] = None) -> str:
        return self.complete_detailed(prompt, context=context).text

    def complete_detailed(
        self, prompt: str, *, context: Optional[str] = None
    ) -> ReasonerResponse:
        final_prompt = prompt if context is None else f"{context}\n\n{prompt}"

        start = time.monotonic()
        # Intento principal con `model`.
        text, err = self._try_call(self.model, final_prompt)
        fallback_used = False

        if text is None and self.fallback_model:
            # Caída suave al fallback_model (misma URL).
            text, err2 = self._try_call(self.fallback_model, final_prompt)
            fallback_used = text is not None
            if text is None:
                raise ReasonerError(
                    f"Ollama falló con {self.model} y fallback "
                    f"{self.fallback_model}: {err or err2}"
                )
        elif text is None:
            raise ReasonerError(f"Ollama falló con {self.model}: {err}")

        latency_ms = int((time.monotonic() - start) * 1000)
        return ReasonerResponse(
            text=text,
            backend=self.name,
            model=self.fallback_model if fallback_used else self.model,
            latency_ms=latency_ms,
            fallback_used=fallback_used,
        )

    def health(self) -> bool:
        """Ping suave al endpoint (devuelve False si no responde)."""
        try:
            base = self.url.rsplit("/api/", 1)[0]
            req = urllib.request.Request(
                f"{base}/api/tags", headers={"Accept": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                return 200 <= resp.status < 300
        except Exception:
            return False

    # ---- internas ---------------------------------------------------------

    def _try_call(self, model: str, prompt: str) -> tuple[Optional[str], Optional[str]]:
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }
        body = json.dumps(payload).encode("utf-8")

        last_err: Optional[str] = None
        for attempt in range(1, self.retries + 1):
            try:
                req = urllib.request.Request(
                    self.url,
                    data=body,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                data = json.loads(raw)
                return str(data.get("response", "")).strip(), None
            except urllib.error.URLError as exc:
                last_err = f"{type(exc).__name__}: {exc}"
            except (json.JSONDecodeError, ValueError) as exc:
                last_err = f"Respuesta no-JSON: {exc}"
            except Exception as exc:  # pragma: no cover
                last_err = f"{type(exc).__name__}: {exc}"

            # Backoff exponencial antes de reintentar.
            if attempt < self.retries:
                time.sleep(min(2 ** attempt, 8))

        return None, last_err


__all__ = ["OllamaReasoner"]
