"""
hades_core — Núcleo compartido entre HADES Free y HADES Pro.

Expone:
    - Config:        carga de hades.yaml + overrides por env
    - ScopeGuard:    bloqueo de targets fuera de whitelist (SAFE_RANGES + scope.yaml)
    - Catalog:       TOOL_CATALOG + DISTRO_TOOLS factorizados
    - SystemInfo:    detección de distro y herramientas instaladas
    - Reasoner:      interfaz pluggable para backends LLM (Ollama, Claude, NoOp)

Compatibilidad: preserva la filosofía single-file de HADES Free/Pro. Todo el
núcleo es opt-in: un wrapper de 20 líneas puede seguir conviviendo con el
código actual sin romper la CLI ni los reportes.
"""

from .config import Config, load_config
from .scope import ScopeGuard, ScopeDenied
from .catalog import TOOL_CATALOG, DISTRO_TOOLS, CATEGORIES, catalog_for_distro
from .system import SystemInfo, detect_distro, detect_tools
from .reasoner import Reasoner, ReasonerError, get_reasoner
from .logging import get_logger

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # config
    "Config", "load_config",
    # scope
    "ScopeGuard", "ScopeDenied",
    # catalog
    "TOOL_CATALOG", "DISTRO_TOOLS", "CATEGORIES", "catalog_for_distro",
    # system
    "SystemInfo", "detect_distro", "detect_tools",
    # reasoner
    "Reasoner", "ReasonerError", "get_reasoner",
    # logging
    "get_logger",
]
