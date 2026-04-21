"""
hades_core.logging — Factory de loggers consistentes para el ecosistema.

No reemplaza al logging de stdlib — es un thin wrapper con nivel,
formato y archivo común para toda la CLI.
"""

from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path
from typing import Optional

_DEFAULT_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def get_logger(
    name: str = "hades",
    level: str = "INFO",
    file: Optional[str] = None,
) -> logging.Logger:
    """Devuelve un logger configurado (idempotente: no duplica handlers)."""
    logger = logging.getLogger(name)

    # Nunca bajar el nivel si ya estaba configurado por el caller.
    try:
        lvl = getattr(logging, level.upper())
    except AttributeError:
        lvl = logging.INFO
    logger.setLevel(lvl)

    # Consola: handler único por nombre.
    if not any(getattr(h, "_hades_console", False) for h in logger.handlers):
        ch = logging.StreamHandler()
        ch.setFormatter(logging.Formatter(_DEFAULT_FORMAT))
        ch._hades_console = True  # type: ignore[attr-defined]
        logger.addHandler(ch)

    # Archivo opcional (rotación básica, ~2 MB).
    if file:
        path = Path(file).expanduser()
        if not any(getattr(h, "_hades_file_path", None) == str(path)
                   for h in logger.handlers):
            path.parent.mkdir(parents=True, exist_ok=True)
            fh = logging.handlers.RotatingFileHandler(
                path, maxBytes=2 * 1024 * 1024, backupCount=3,
                encoding="utf-8",
            )
            fh.setFormatter(logging.Formatter(_DEFAULT_FORMAT))
            fh._hades_file_path = str(path)  # type: ignore[attr-defined]
            logger.addHandler(fh)

    logger.propagate = False
    return logger


__all__ = ["get_logger"]
