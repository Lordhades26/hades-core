#!/usr/bin/env python3
"""
hades_agent.py — agente autónomo de referencia construido sobre hades-core.

Demuestra en ~400 líneas la arquitectura objetivo descrita en MIGRATION.md:
config centralizado, scope guard, reasoner pluggable, catálogo de
herramientas y logging uniforme. Reemplaza el patrón single-file
tradicional (hades_local.py, hades_pro.py) manteniendo la filosofía CLI.

Comandos:
    hades_agent.py status
    hades_agent.py scan <TARGET>
    hades_agent.py recon <TARGET>
    hades_agent.py audit <TARGET>
    hades_agent.py fullaudit <NETWORK>
    hades_agent.py ask <PROMPT...>
    hades_agent.py tools

Variables de entorno útiles:
    HADES_CONFIG=./hades.yaml
    HADES_REASONER_BACKEND=noop     (modo offline, sin Ollama)
    HADES_SCOPE_FILE=./scope.yaml
    HADES_LOG_LEVEL=DEBUG
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Permite correr este archivo sin `pip install -e` — añade src/ al sys.path.
_HERE = Path(__file__).resolve().parent
if (_HERE.parent / "src").is_dir():
    sys.path.insert(0, str(_HERE.parent / "src"))

from hades_core import (  # noqa: E402
    Config,
    ScopeDenied,
    ScopeGuard,
    catalog_for_distro,
    get_logger,
    get_reasoner,
    load_config,
)
from hades_core.reasoner import ReasonerError  # noqa: E402
from hades_core.system import collect as collect_system  # noqa: E402


# ╔════════════════════════════════════════════════════════════════════╗
# ║                          AGENTE                                    ║
# ╚════════════════════════════════════════════════════════════════════╝


class HadesAgent:
    """Agente de ciberseguridad autónomo de referencia."""

    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.log = get_logger(
            "hades-agent",
            level=cfg.logging.get("level", "INFO"),
            file=cfg.logging.get("file"),
        )
        self.reasoner = get_reasoner(cfg.reasoner)
        self.sysinfo = collect_system()
        self.scope = self._init_scope()
        self.catalog = catalog_for_distro(self.sysinfo.distro, cfg.edition)

        cfg.reports_dir.mkdir(parents=True, exist_ok=True)

        self.log.info(
            "HADES-AGENT up | edition=%s distro=%s wsl=%s tools=%d/%d reasoner=%s",
            cfg.edition, self.sysinfo.distro, self.sysinfo.in_wsl,
            len(self.sysinfo.available()), len(self.sysinfo.tools),
            self.reasoner.name,
        )

    # ---- setup --------------------------------------------------------

    def _init_scope(self) -> ScopeGuard:
        scope_file = self.cfg.scope.get("file")
        if scope_file:
            p = Path(scope_file).expanduser()
            if p.is_file():
                self.log.info("Scope cargado desde %s", p)
                return ScopeGuard.from_yaml(p)
            self.log.warning("Scope %s no existe, fallback a legacy", p)
        # Fallback compatible con SAFE_RANGES de hades_pro.py v3.0.
        return ScopeGuard.legacy([
            "192.168.", "10.", "172.16.", "172.17.", "172.18.",
            "172.19.", "172.20.", "172.27.", "127.", "localhost",
        ])

    # ---- utilidades ---------------------------------------------------

    def _has(self, tool: str) -> bool:
        return bool(self.sysinfo.tools.get(tool))

    def _run(self, cmd: List[str], timeout: int = 120) -> str:
        """Ejecuta un comando y devuelve stdout combinado con stderr."""
        if not cmd:
            return ""
        self.log.debug("exec: %s", shlex.join(cmd))
        try:
            p = subprocess.run(
                cmd, capture_output=True, text=True,
                timeout=timeout, check=False,
            )
            return (p.stdout or "") + (p.stderr or "")
        except subprocess.TimeoutExpired:
            return f"[TIMEOUT tras {timeout}s]"
        except FileNotFoundError:
            return f"[herramienta no disponible: {cmd[0]}]"

    def _scope_ok(self, target: str) -> bool:
        try:
            self.scope.check(target)
            return True
        except ScopeDenied as exc:
            self.log.warning("scope denied: %s", exc)
            return False

    def _save_report(self, name: str, markdown: str) -> Path:
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
        out = self.cfg.reports_dir / f"{ts}_{safe}.md"
        out.write_text(markdown, encoding="utf-8")
        self.log.info("reporte → %s", out)
        return out

    # ---- comandos de alto nivel --------------------------------------

    def status(self) -> int:
        print(_banner())
        print(f"  edition        : {self.cfg.edition}")
        print(f"  distro         : {self.sysinfo.distro} (WSL={self.sysinfo.in_wsl})")
        print(f"  reasoner       : {self.reasoner.name} / {self.reasoner.model}")
        print(f"  reasoner health: {'ok' if self.reasoner.health() else 'offline'}")
        print(f"  scope          : {self.scope.describe()}")
        print(f"  catálogo       : {len(self.catalog)} herramientas para {self.sysinfo.distro}/{self.cfg.edition}")
        avail = self.sysinfo.available()
        print(f"  instaladas     : {len(avail)} / {len(self.sysinfo.tools)}")
        print(f"  reports_dir    : {self.cfg.reports_dir}")
        if self.cfg.source:
            print(f"  config source  : {self.cfg.source}")
        return 0

    def tools(self) -> int:
        """Lista el catálogo relevante y marca las instaladas."""
        if not self.catalog:
            print(f"[!] Sin catálogo para distro={self.sysinfo.distro}")
            return 1
        by_cat: Dict[str, List[str]] = {}
        for name, meta in self.catalog.items():
            by_cat.setdefault(str(meta["cat"]), []).append(name)
        for cat in sorted(by_cat):
            print(f"\n=== {cat} ===")
            for name in sorted(by_cat[cat]):
                mark = "✔" if self._has(name) else "·"
                desc = self.catalog[name].get("desc", "")
                print(f"  {mark} {name:<16} {desc}")
        return 0

    def ask(self, prompt: str) -> int:
        """Pregunta libre al reasoner."""
        try:
            resp = self.reasoner.complete_detailed(prompt)
        except ReasonerError as exc:
            self.log.error("reasoner falló: %s", exc)
            return 2
        print(f"[{resp.backend}/{resp.model} {resp.latency_ms or 0}ms"
              + (" fallback" if resp.fallback_used else "") + "]")
        print(resp.text)
        return 0

    def scan(self, target: str) -> int:
        if not self._scope_ok(target):
            return 3
        if not self._has("nmap"):
            self.log.error("nmap no está instalado")
            return 4
        raw = self._run(["nmap", "-T4", "-F", target], timeout=120)
        print(raw)
        return 0

    def recon(self, target: str) -> int:
        if not self._scope_ok(target):
            return 3
        parts: List[str] = [f"# Reconocimiento de {target}\n"]
        if self._has("nmap"):
            parts.append("## nmap -sV -T4\n```\n"
                         + self._run(["nmap", "-sV", "-T4", target], timeout=180)
                         + "\n```\n")
        if self._has("whois"):
            parts.append("## whois\n```\n"
                         + self._run(["whois", target], timeout=30)
                         + "\n```\n")
        if self._has("dig"):
            parts.append("## dig any\n```\n"
                         + self._run(["dig", "+short", target], timeout=30)
                         + "\n```\n")
        context = "\n".join(parts)
        self.log.info("pidiendo análisis IA (context=%d chars)", len(context))
        try:
            ai = self.reasoner.complete(
                "Evalúa el reconocimiento previo. Entrega: nivel de riesgo, "
                "vectores de ataque probables y 3 pasos concretos siguientes.",
                context=context,
            )
        except ReasonerError as exc:
            ai = f"[reasoner falló: {exc}]"
        md = context + "\n## Análisis IA\n" + ai + "\n"
        self._save_report(f"recon_{target}", md)
        print(md)
        return 0

    def audit(self, target: str) -> int:
        """Auditoría de un host con mapeo a controles ISO 27001."""
        if not self._scope_ok(target):
            return 3
        scan_txt = (
            self._run(["nmap", "-sV", "-sC", "-T4", target], timeout=300)
            if self._has("nmap") else "[nmap no disponible]"
        )
        ssl_txt = ""
        if self._has("openssl") and ":" not in target:
            ssl_txt = self._run(
                ["bash", "-c",
                 f"echo | openssl s_client -connect {target}:443 -servername {target} 2>&1 | head -30"],
                timeout=30,
            )
        prompt = (
            "Eres un auditor ISO 27001. Evalúa el host siguiendo "
            "A.8 (gestión de activos), A.13 (seguridad de redes) y "
            "A.14 (adquisición/desarrollo). Estructura: (1) hallazgos, "
            "(2) riesgo, (3) controles ISO aplicables, (4) remediación."
        )
        ctx = f"### nmap\n```\n{scan_txt}\n```\n\n### SSL\n```\n{ssl_txt}\n```"
        try:
            ai = self.reasoner.complete(prompt, context=ctx)
        except ReasonerError as exc:
            ai = f"[reasoner falló: {exc}]"
        md = (f"# Auditoría ISO 27001 — {target}\n"
              f"Fecha: {datetime.now().isoformat(timespec='seconds')}\n\n"
              f"{ctx}\n\n## Análisis IA\n{ai}\n")
        self._save_report(f"audit_{target}", md)
        print(md)
        return 0

    def fullaudit(self, network: str) -> int:
        """Pipeline completo: discovery → scan por host → reporte agregado."""
        if not self._scope_ok(network):
            return 3
        if not self._has("nmap"):
            self.log.error("fullaudit requiere nmap")
            return 4
        self.log.info("fase 1: discovery en %s", network)
        sn = self._run(["nmap", "-sn", network], timeout=240)
        hosts = _extract_hosts(sn)
        self.log.info("fase 2: %d hosts vivos", len(hosts))

        per_host: Dict[str, str] = {}
        for i, h in enumerate(hosts, 1):
            self.log.info("  [%d/%d] %s", i, len(hosts), h)
            if not self._scope_ok(h):
                continue
            per_host[h] = self._run(
                ["nmap", "-sV", "--script", "vuln", "-T4", h], timeout=600
            )

        self.log.info("fase 3: análisis IA agregado")
        summary_ctx = "\n\n".join(
            f"## {h}\n```\n{out[:4000]}\n```" for h, out in per_host.items()
        )
        try:
            ai = self.reasoner.complete(
                "Eres el lead de un red team. Revisa los resultados por host "
                "y entrega una matriz de riesgo (host × severidad) más las "
                "3 acciones prioritarias para el CISO.",
                context=summary_ctx,
            )
        except ReasonerError as exc:
            ai = f"[reasoner falló: {exc}]"
        md = (f"# Auditoría completa — {network}\n"
              f"Fecha: {datetime.now().isoformat(timespec='seconds')}\n"
              f"Hosts descubiertos: {len(hosts)}\n\n"
              f"{summary_ctx}\n\n## Resumen ejecutivo\n{ai}\n")
        self._save_report(f"fullaudit_{network.replace('/', '_')}", md)
        print(f"[+] Reporte generado sobre {len(hosts)} hosts.")
        return 0


# ╔════════════════════════════════════════════════════════════════════╗
# ║                          HELPERS                                   ║
# ╚════════════════════════════════════════════════════════════════════╝


def _extract_hosts(nmap_sn_output: str) -> List[str]:
    """Extrae IPs `Host is up` de la salida de `nmap -sn`."""
    hosts: List[str] = []
    for line in nmap_sn_output.splitlines():
        line = line.strip()
        if line.startswith("Nmap scan report for "):
            token = line.rsplit(" ", 1)[-1].strip("()")
            if token:
                hosts.append(token)
    return hosts


def _banner() -> str:
    return (
        "\n"
        " ██╗  ██╗ █████╗ ██████╗ ███████╗███████╗\n"
        " ██║  ██║██╔══██╗██╔══██╗██╔════╝██╔════╝\n"
        " ███████║███████║██║  ██║█████╗  ███████╗\n"
        " ██╔══██║██╔══██║██║  ██║██╔══╝  ╚════██║\n"
        " ██║  ██║██║  ██║██████╔╝███████╗███████║\n"
        " ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝ ╚══════╝╚══════╝\n"
        "        AUTONOMOUS SECURITY AGENT — reference implementation\n"
    )


# ╔════════════════════════════════════════════════════════════════════╗
# ║                             CLI                                    ║
# ╚════════════════════════════════════════════════════════════════════╝


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="hades-agent",
        description="Agente autónomo de ciberseguridad (reference impl).",
    )
    p.add_argument("--config", default=os.environ.get("HADES_CONFIG"))
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Imprime estado del agente.")
    sub.add_parser("tools",  help="Lista el catálogo de herramientas.")

    sp = sub.add_parser("scan",  help="Escaneo rápido de puertos.")
    sp.add_argument("target")
    sp = sub.add_parser("recon", help="Reconocimiento + IA.")
    sp.add_argument("target")
    sp = sub.add_parser("audit", help="Auditoría ISO 27001 de un host.")
    sp.add_argument("target")
    sp = sub.add_parser("fullaudit", help="Pipeline completo (discovery→scan→IA).")
    sp.add_argument("network")
    sp = sub.add_parser("ask",   help="Pregunta libre al reasoner.")
    sp.add_argument("prompt", nargs="+")

    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = load_config(args.config)
    agent = HadesAgent(cfg)

    if args.cmd == "status":
        return agent.status()
    if args.cmd == "tools":
        return agent.tools()
    if args.cmd == "scan":
        return agent.scan(args.target)
    if args.cmd == "recon":
        return agent.recon(args.target)
    if args.cmd == "audit":
        return agent.audit(args.target)
    if args.cmd == "fullaudit":
        return agent.fullaudit(args.network)
    if args.cmd == "ask":
        return agent.ask(" ".join(args.prompt))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
