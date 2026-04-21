#!/usr/bin/env python3
"""
hades_pro_wrapper.py — ejemplo mínimo de cómo adoptar `hades-core` desde
`hades_pro.py` SIN reescribir los scanners existentes.

Este archivo NO reemplaza a `hades_pro.py`. Es una demo concreta de la
migración por capas descrita en MIGRATION.md:

    hades_pro.py        (lo que ya tienes, single-file)
        │
        ├── importa constantes → ahora resueltas por hades-core
        ├── llama a Ollama    → ahora vía Reasoner
        └── verifica scope     → ahora vía ScopeGuard

Uso directo (demo):

    python3 hades_pro_wrapper.py --target 192.168.1.1

Producción:

    copiar Paso 1..6 de MIGRATION.md dentro del `hades_pro.py` real.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Import condicional para poder correr este ejemplo en repos donde
# hades-core aún no está instalado como paquete.
try:
    from hades_core import (
        Config,
        ScopeGuard,
        ScopeDenied,
        get_logger,
        get_reasoner,
        load_config,
    )
    from hades_core.system import collect as collect_system
except ImportError:
    # Fallback para ejecución in-tree sin `pip install -e`.
    HERE = Path(__file__).resolve().parent
    sys.path.insert(0, str(HERE.parent / "src"))
    from hades_core import (  # type: ignore  # noqa: E402
        Config,
        ScopeGuard,
        ScopeDenied,
        get_logger,
        get_reasoner,
        load_config,
    )
    from hades_core.system import collect as collect_system  # type: ignore  # noqa: E402


class HadesProEngine:
    """Equivalente compacto del `HadesEngine` de hades_pro.py (demo)."""

    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.log = get_logger(
            "hades-pro",
            level=cfg.logging.get("level", "INFO"),
            file=cfg.logging.get("file"),
        )

        # Reasoner pluggable (Ollama por defecto).
        self.reasoner = get_reasoner(cfg.reasoner)

        # Scope: preferimos scope.yaml declarativo, con fallback legacy
        # para compatibilidad 1:1 con SAFE_RANGES del Pro actual.
        scope_file = cfg.scope.get("file")
        if scope_file and Path(scope_file).expanduser().is_file():
            self.scope = ScopeGuard.from_yaml(scope_file)
            self.log.info("Scope cargado desde %s", scope_file)
        else:
            self.scope = ScopeGuard.legacy([
                "192.168.", "10.", "172.16.", "172.17.", "172.18.",
                "172.19.", "172.20.", "172.27.", "127.", "localhost",
            ])
            self.log.info("Scope: SAFE_RANGES legacy (fallback)")

    # ---- operaciones ------------------------------------------------------

    def status(self) -> None:
        sysinfo = collect_system()
        self.log.info(
            "HADES-PRO (wrapper) | edition=%s | distro=%s wsl=%s | %d/%d tools detectadas",
            self.cfg.edition,
            sysinfo.distro,
            sysinfo.in_wsl,
            len(sysinfo.available()),
            len(sysinfo.tools),
        )
        self.log.info("Reasoner: backend=%s model=%s", self.reasoner.name, self.reasoner.model)

    def audit(self, target: str) -> None:
        try:
            self.scope.check(target)
        except ScopeDenied as exc:
            self.log.warning("Target rechazado por scope: %s", exc)
            return

        # Aquí iría la invocación real de `nmap -sV -sC -p-`,
        # `nikto`, `openssl`, etc. En esta demo solo razonamos sobre
        # un puerto hipotético 22 abierto para mostrar el flujo.
        prompt = (
            f"Audita el host {target}. Puerto 22 (ssh) abierto con "
            "Dropbear sshd 2019.78. Entrega riesgo y recomendaciones."
        )
        resp = self.reasoner.complete_detailed(prompt)
        self.log.info(
            "audit %s | backend=%s model=%s fallback=%s %sms",
            target, resp.backend, resp.model, resp.fallback_used, resp.latency_ms,
        )
        print("─── respuesta del reasoner ───")
        print(resp.text)


# ---- CLI -------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HADES Pro wrapper (demo)")
    parser.add_argument(
        "--config",
        default=os.environ.get("HADES_CONFIG"),
        help="Ruta a hades.yaml (default: env HADES_CONFIG o DEFAULTS).",
    )
    parser.add_argument("--target", help="Host a auditar (modo demo).")
    parser.add_argument(
        "cmd",
        nargs="?",
        default="status",
        choices=("status", "audit"),
        help="Comando (default: status).",
    )
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    engine = HadesProEngine(cfg)

    if args.cmd == "status":
        engine.status()
        return 0
    if args.cmd == "audit":
        if not args.target:
            parser.error("audit requiere --target")
        engine.audit(args.target)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
