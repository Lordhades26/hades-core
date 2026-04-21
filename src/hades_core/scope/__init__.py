"""
hades_core.scope — Guardia de scope (SAFE_RANGES).

Dos formatos soportados:

    1. Legacy (string-prefix list) — compatible con HADES_PRO v3.0:
         ScopeGuard(allow=["192.168.", "10.", "127.", "localhost"])

    2. Formato nuevo (YAML declarativo, examples/scope.yaml):
         ScopeGuard.from_yaml("scope.yaml")
         scope.yaml:
             allow:
               cidrs:    ["192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12"]
               hosts:    ["localhost", "127.0.0.1"]
               prefixes: []
             deny:
               cidrs:    ["0.0.0.0/0"]    # explicit deny as safety net
               hosts:    []

El guard PRIORIZA `deny` sobre `allow` para evitar que una política muy
abierta deje activo un escaneo en internet.
"""

from __future__ import annotations

import ipaddress
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Optional, Sequence

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore


class ScopeDenied(PermissionError):
    """Se lanza cuando un target viola la política de scope."""


@dataclass
class ScopeGuard:
    """Guardia declarativa de targets autorizados.

    Modo legacy: `allow` puede ser una lista de *prefixes* (compatibilidad con
    la constante SAFE_RANGES del código actual).

    Modo nuevo: `allow_cidrs`, `allow_hosts`, `deny_cidrs`, `deny_hosts`.

    Un target está permitido si:
      - no matchea ningún deny, Y
      - matchea al menos un allow (CIDR, host o prefix)

    Si `allow` está totalmente vacío, el guard es "deny-all".
    """

    allow: Sequence[str] = field(default_factory=list)          # legacy prefixes
    allow_cidrs: Sequence[str] = field(default_factory=list)
    allow_hosts: Sequence[str] = field(default_factory=list)
    deny_cidrs: Sequence[str] = field(default_factory=list)
    deny_hosts: Sequence[str] = field(default_factory=list)

    # ---- factory ----------------------------------------------------------

    @classmethod
    def legacy(cls, prefixes: Iterable[str]) -> "ScopeGuard":
        """Construye un guard al estilo HADES_PRO v3.0 (solo prefijos)."""
        return cls(allow=list(prefixes))

    @classmethod
    def from_mapping(cls, data: dict) -> "ScopeGuard":
        allow = data.get("allow") or {}
        deny = data.get("deny") or {}
        return cls(
            allow=list(allow.get("prefixes") or []),
            allow_cidrs=list(allow.get("cidrs") or []),
            allow_hosts=list(allow.get("hosts") or []),
            deny_cidrs=list(deny.get("cidrs") or []),
            deny_hosts=list(deny.get("hosts") or []),
        )

    @classmethod
    def from_yaml(cls, path: str | Path) -> "ScopeGuard":
        if yaml is None:  # pragma: no cover
            raise RuntimeError("PyYAML requerido para ScopeGuard.from_yaml")
        p = Path(path).expanduser()
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if not isinstance(data, dict):
            raise ValueError(f"{p} debe contener un mapping en la raíz")
        return cls.from_mapping(data)

    # ---- API --------------------------------------------------------------

    def allows(self, target: str) -> bool:
        """True si el target está autorizado. No lanza."""
        try:
            self.check(target)
            return True
        except ScopeDenied:
            return False

    def check(self, target: str) -> None:
        """Valida un target. Lanza `ScopeDenied` si viola la política.

        `target` puede ser una IP, un hostname, una red CIDR, o un rango con
        dash ("192.168.1.1-50"). Se valida primero la parte de host.
        """
        host = _extract_host(target)

        # 1. Deny explícito siempre gana.
        if host in set(self.deny_hosts):
            raise ScopeDenied(f"Host denegado por scope: {host}")
        ip = _try_parse_ip(host)
        if ip is not None:
            for cidr in self.deny_cidrs:
                if _ip_in_cidr(ip, cidr):
                    raise ScopeDenied(
                        f"IP {ip} en CIDR denegado {cidr}"
                    )

        # 2. Allow: al menos una coincidencia.
        if not self._has_any_allow_rule():
            raise ScopeDenied(
                "Scope vacío: no hay reglas allow (deny-all por defecto)"
            )

        if host in set(self.allow_hosts):
            return
        if any(host.startswith(p) for p in self.allow):
            return
        if ip is not None:
            for cidr in self.allow_cidrs:
                if _ip_in_cidr(ip, cidr):
                    return

        raise ScopeDenied(
            f"Target fuera de scope: {target} (host={host})"
        )

    # ---- utilidades -------------------------------------------------------

    def describe(self) -> str:
        parts: List[str] = []
        if self.allow:
            parts.append(f"allow_prefixes={list(self.allow)}")
        if self.allow_cidrs:
            parts.append(f"allow_cidrs={list(self.allow_cidrs)}")
        if self.allow_hosts:
            parts.append(f"allow_hosts={list(self.allow_hosts)}")
        if self.deny_cidrs:
            parts.append(f"deny_cidrs={list(self.deny_cidrs)}")
        if self.deny_hosts:
            parts.append(f"deny_hosts={list(self.deny_hosts)}")
        return "ScopeGuard(" + ", ".join(parts) + ")"

    def _has_any_allow_rule(self) -> bool:
        return bool(self.allow or self.allow_cidrs or self.allow_hosts)


# ---- helpers --------------------------------------------------------------

def _extract_host(target: str) -> str:
    """Extrae el host base de formas aceptadas por nmap/iwlist/etc."""
    t = target.strip()
    # Scheme http(s)://
    if "://" in t:
        t = t.split("://", 1)[1]
    # Path o query
    for sep in ("/", "?", "#"):
        if sep in t:
            t = t.split(sep, 1)[0]
    # Dash range (nmap): 192.168.1.1-50 → usamos la primera IP
    if "-" in t and _looks_like_ipv4(t.split("-", 1)[0]):
        t = t.split("-", 1)[0]
    # Puerto
    if t.count(":") == 1 and not _looks_like_ipv6(t):
        t = t.split(":", 1)[0]
    return t


def _looks_like_ipv4(s: str) -> bool:
    parts = s.split(".")
    return len(parts) == 4 and all(p.isdigit() for p in parts)


def _looks_like_ipv6(s: str) -> bool:
    return s.count(":") >= 2


def _try_parse_ip(host: str) -> Optional[ipaddress._BaseAddress]:
    try:
        return ipaddress.ip_address(host)
    except ValueError:
        return None


def _ip_in_cidr(ip: ipaddress._BaseAddress, cidr: str) -> bool:
    try:
        net = ipaddress.ip_network(cidr, strict=False)
    except ValueError:
        return False
    return ip in net


__all__ = ["ScopeGuard", "ScopeDenied"]
