"""
hades_core.system — Detección de distro y herramientas instaladas.

Reemplaza las rutinas ad-hoc de hades_local.py / hades_pro.py (que
parseaban /etc/os-release y hacían `shutil.which` manualmente). Devuelve
un `SystemInfo` serializable para reportes.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from ..catalog import DISTRO_TOOLS, TOOL_CATALOG


@dataclass
class SystemInfo:
    """Snapshot del host donde corre HADES."""

    distro:   str                     # kali / parrot / ubuntu / debian / wsl / unknown
    os_id:    str                     # ID bruto de /etc/os-release
    version:  str                     # VERSION_ID de /etc/os-release
    in_wsl:   bool
    tools:    Dict[str, Optional[str]] = field(default_factory=dict)

    def available(self) -> List[str]:
        return [name for name, path in self.tools.items() if path]

    def missing(self) -> List[str]:
        return [name for name, path in self.tools.items() if not path]

    def as_dict(self) -> Dict[str, object]:
        return asdict(self)


# ---- detección ------------------------------------------------------------

def detect_distro(os_release: str | Path = "/etc/os-release") -> Dict[str, str]:
    """Parsea /etc/os-release y devuelve {distro, id, version, in_wsl}."""
    data: Dict[str, str] = {}
    try:
        content = Path(os_release).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {"distro": "unknown", "id": "", "version": "", "in_wsl": "false"}

    for line in content.splitlines():
        if "=" not in line or line.lstrip().startswith("#"):
            continue
        k, _, v = line.partition("=")
        data[k.strip()] = v.strip().strip('"').strip("'")

    raw_id = (data.get("ID") or "").lower()
    like = (data.get("ID_LIKE") or "").lower()
    version = data.get("VERSION_ID") or data.get("BUILD_ID") or ""

    # Normalización a nuestras cinco familias soportadas.
    distro = "unknown"
    if "kali" in raw_id or "kali" in like:
        distro = "kali"
    elif "parrot" in raw_id or "parrot" in like:
        distro = "parrot"
    elif "purple" in raw_id:
        distro = "purple"
    elif raw_id == "ubuntu" or "ubuntu" in like:
        distro = "ubuntu"
    elif raw_id in ("debian",) or "debian" in like:
        distro = "debian"

    in_wsl = _detect_wsl()
    return {"distro": distro, "id": raw_id, "version": version,
            "in_wsl": "true" if in_wsl else "false"}


def _detect_wsl() -> bool:
    try:
        with open("/proc/version", "r", encoding="utf-8") as f:
            content = f.read().lower()
        return "microsoft" in content or "wsl" in content
    except OSError:
        return False


def detect_tools(
    tools: Optional[Iterable[str]] = None,
) -> Dict[str, Optional[str]]:
    """Mapea tool → path (o None si no está en $PATH).

    Si `tools` es None, detecta el superset del catálogo.
    """
    if tools is None:
        tools = list(TOOL_CATALOG.keys())
    return {name: shutil.which(name) for name in tools}


def collect(os_release: str | Path = "/etc/os-release") -> SystemInfo:
    """Conveniencia: detecta distro + herramientas en una sola llamada."""
    d = detect_distro(os_release)
    distro = d["distro"]
    expected = DISTRO_TOOLS.get(distro, list(TOOL_CATALOG.keys()))
    return SystemInfo(
        distro=distro,
        os_id=d["id"],
        version=d["version"],
        in_wsl=d["in_wsl"] == "true",
        tools=detect_tools(expected),
    )


__all__ = ["SystemInfo", "detect_distro", "detect_tools", "collect"]
