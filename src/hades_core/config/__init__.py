"""
hades_core.config — Carga de configuración YAML con overrides por variable
de entorno y manejo seguro de secretos.

Formato objetivo (examples/hades.yaml):

    edition: free | pro
    reports_dir: ~/hades_reports
    auto_interval: 1800
    reasoner:
      backend: ollama
      model: HADES-AUTO
      fallback_model: qwen2.5:7b
      timeout: 180
      max_tokens: 1200
      temperature: 0.3
      url: http://172.27.64.1:11434/api/generate
    scope:
      file: ./scope.yaml
    logging:
      level: INFO
      file: /tmp/hades.log

Overrides por env (prefijo HADES_):
    HADES_EDITION, HADES_REPORTS_DIR, HADES_AUTO_INTERVAL,
    HADES_REASONER_BACKEND, HADES_REASONER_MODEL, HADES_REASONER_URL,
    HADES_REASONER_TIMEOUT, HADES_SCOPE_FILE, HADES_LOG_LEVEL.

Secretos (API keys, tokens) NUNCA se leen del YAML: sólo de env.
    HADES_CLAUDE_API_KEY, HADES_MOLTBOOK_API_KEY, ...
"""

from __future__ import annotations

import os
import copy
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

try:
    import yaml  # type: ignore
except ImportError as exc:  # pragma: no cover - hard dependency
    raise RuntimeError(
        "hades-core requiere PyYAML: pip install PyYAML"
    ) from exc


DEFAULTS: Dict[str, Any] = {
    "edition": "free",
    "reports_dir": "~/hades_reports",
    "auto_interval": 1800,
    "reasoner": {
        "backend": "ollama",
        "model": "HADES-AUTO",
        "fallback_model": "qwen2.5:7b",
        "timeout": 180,
        "max_tokens": 1200,
        "temperature": 0.3,
        "url": "http://localhost:11434/api/generate",
    },
    "scope": {
        "file": None,
    },
    "logging": {
        "level": "INFO",
        "file": "/tmp/hades.log",
    },
}

ENV_MAP: Dict[str, str] = {
    "HADES_EDITION":          "edition",
    "HADES_REPORTS_DIR":      "reports_dir",
    "HADES_AUTO_INTERVAL":    "auto_interval",
    "HADES_REASONER_BACKEND": "reasoner.backend",
    "HADES_REASONER_MODEL":   "reasoner.model",
    "HADES_REASONER_URL":     "reasoner.url",
    "HADES_REASONER_TIMEOUT": "reasoner.timeout",
    "HADES_SCOPE_FILE":       "scope.file",
    "HADES_LOG_LEVEL":        "logging.level",
    "HADES_LOG_FILE":         "logging.file",
}


class ConfigError(ValueError):
    """Configuración inválida (YAML malformado, tipo incorrecto, etc.)."""


@dataclass
class Config:
    """Config inmutable de HADES. Accesible como dict vía `.as_dict()`."""

    edition: str
    reports_dir: Path
    auto_interval: int
    reasoner: Dict[str, Any]
    scope: Dict[str, Any]
    logging: Dict[str, Any]
    source: Optional[Path] = field(default=None, repr=False)

    def as_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["reports_dir"] = str(self.reports_dir)
        d.pop("source", None)
        return d

    # Azúcar para acceder a secretos desde env sin enseñarlos en logs.
    @staticmethod
    def secret(env_var: str, default: Optional[str] = None) -> Optional[str]:
        """Lee un secreto exclusivamente desde variable de entorno.

        Nunca desde YAML. Nunca lo incluimos en `as_dict()`. Devuelve `default`
        si no está definido (útil para tests y modo offline).
        """
        v = os.environ.get(env_var)
        return v if v not in (None, "") else default


def _deep_merge(base: Dict[str, Any], override: Mapping[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, Mapping) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _apply_env_overrides(data: Dict[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(data)
    for env_key, dotted in ENV_MAP.items():
        val = os.environ.get(env_key)
        if val is None or val == "":
            continue
        _set_dotted(out, dotted, _coerce(val))
    return out


def _set_dotted(d: Dict[str, Any], dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    cur: Any = d
    for p in parts[:-1]:
        if not isinstance(cur.get(p), dict):
            cur[p] = {}
        cur = cur[p]
    cur[parts[-1]] = value


def _coerce(raw: str) -> Any:
    lower = raw.strip().lower()
    if lower in ("true", "false"):
        return lower == "true"
    try:
        if "." in raw:
            return float(raw)
        return int(raw)
    except ValueError:
        return raw


def load_config(path: Optional[str | Path] = None) -> Config:
    """Carga configuración desde un YAML opcional + overrides por env.

    Orden de precedencia (mayor gana):
      1. Variables de entorno HADES_*
      2. YAML en `path` (o `HADES_CONFIG` si existe)
      3. Valores por defecto (DEFAULTS)

    Si `path` no existe y tampoco hay `HADES_CONFIG`, devuelve DEFAULTS +
    overrides por env (comportamiento seguro para tests).
    """
    yaml_path: Optional[Path] = None

    if path is not None:
        yaml_path = Path(path).expanduser()
    elif os.environ.get("HADES_CONFIG"):
        yaml_path = Path(os.environ["HADES_CONFIG"]).expanduser()

    raw: Dict[str, Any] = {}
    if yaml_path is not None and yaml_path.is_file():
        try:
            raw = yaml.safe_load(yaml_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            raise ConfigError(f"YAML inválido en {yaml_path}: {exc}") from exc
        if not isinstance(raw, dict):
            raise ConfigError(
                f"El YAML {yaml_path} debe ser un mapping en la raíz"
            )

    merged = _deep_merge(DEFAULTS, raw)
    merged = _apply_env_overrides(merged)

    try:
        reports_dir = Path(str(merged["reports_dir"])).expanduser()
        auto_interval = int(merged["auto_interval"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ConfigError(f"Configuración inválida: {exc}") from exc

    return Config(
        edition=str(merged.get("edition", "free")).lower(),
        reports_dir=reports_dir,
        auto_interval=auto_interval,
        reasoner=dict(merged.get("reasoner", {})),
        scope=dict(merged.get("scope", {})),
        logging=dict(merged.get("logging", {})),
        source=yaml_path if yaml_path and yaml_path.is_file() else None,
    )


__all__ = ["Config", "ConfigError", "load_config", "DEFAULTS", "ENV_MAP"]
