"""Fixtures compartidas para los tests de hades-core."""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Añade `src/` al sys.path cuando se corre `pytest` desde la raíz del
# paquete sin instalarlo. En CI preferimos `pip install -e .` pero este
# fallback mantiene la barrera de entrada baja para contribuidores.
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


# Aislar las variables HADES_* del entorno del desarrollador: muchos tests
# asumen DEFAULTS limpios. Cada test puede añadir las suyas con monkeypatch.
def _drop_hades_env() -> None:
    for k in list(os.environ):
        if k.startswith("HADES_"):
            os.environ.pop(k, None)


def pytest_configure(config):  # noqa: D401 - pytest hook
    _drop_hades_env()
