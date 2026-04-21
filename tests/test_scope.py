"""
Tests para hades_core.scope.

Cubre:
    - Modo legacy (prefijos string, compat HADES_PRO v3.0).
    - Formato nuevo (CIDRs + hosts) cargado desde YAML.
    - Política deny gana sobre allow.
    - Targets con scheme, puerto y rangos dash (formato nmap).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from hades_core.scope import ScopeGuard, ScopeDenied


# ---- legacy (prefijos) ----------------------------------------------------

def test_legacy_prefixes_allow_local_ranges():
    g = ScopeGuard.legacy(["192.168.", "10.", "127.", "localhost"])
    g.check("192.168.1.1")
    g.check("10.0.0.42")
    g.check("127.0.0.1")
    g.check("localhost")


def test_legacy_blocks_public_ip():
    g = ScopeGuard.legacy(["192.168.", "10.", "127."])
    with pytest.raises(ScopeDenied):
        g.check("8.8.8.8")


def test_empty_allow_is_deny_all():
    g = ScopeGuard()
    with pytest.raises(ScopeDenied) as exc:
        g.check("127.0.0.1")
    assert "deny-all" in str(exc.value)


# ---- formato nuevo (CIDR + hosts) -----------------------------------------

def test_cidr_allow_matches_ipv4():
    g = ScopeGuard(allow_cidrs=["192.168.0.0/16", "10.0.0.0/8"])
    assert g.allows("192.168.50.10")
    assert g.allows("10.255.255.1")
    assert not g.allows("172.16.0.1")
    assert not g.allows("172.20.5.5")


def test_host_allowlist():
    g = ScopeGuard(allow_hosts=["scanme.local", "localhost"])
    g.check("scanme.local")
    g.check("localhost")
    with pytest.raises(ScopeDenied):
        g.check("evil.example.com")


def test_deny_overrides_allow():
    g = ScopeGuard(
        allow_cidrs=["192.168.0.0/16"],
        deny_cidrs=["192.168.100.0/24"],
    )
    g.check("192.168.1.1")
    with pytest.raises(ScopeDenied) as exc:
        g.check("192.168.100.50")
    assert "denegado" in str(exc.value).lower()


def test_deny_host_blocks_even_if_allowed_by_cidr():
    g = ScopeGuard(
        allow_cidrs=["10.0.0.0/8"],
        deny_hosts=["10.0.0.99"],
    )
    g.check("10.0.0.1")
    with pytest.raises(ScopeDenied):
        g.check("10.0.0.99")


# ---- normalización de targets ---------------------------------------------

def test_strips_scheme_and_port():
    g = ScopeGuard(allow_hosts=["localhost"], allow_cidrs=["127.0.0.0/8"])
    g.check("http://localhost:8080/admin")
    g.check("https://127.0.0.1:443/")
    g.check("127.0.0.1:22")


def test_dash_range_uses_first_ip():
    g = ScopeGuard(allow_cidrs=["192.168.1.0/24"])
    g.check("192.168.1.1-50")          # nmap range
    with pytest.raises(ScopeDenied):
        g.check("8.8.8.8-9")           # primera IP fuera de scope


# ---- carga desde YAML -----------------------------------------------------

def test_from_yaml_roundtrip(tmp_path: Path):
    yml = tmp_path / "scope.yaml"
    yml.write_text(
        """
allow:
  prefixes: ["172.27."]
  cidrs: ["192.168.0.0/16"]
  hosts: ["localhost"]
deny:
  cidrs: ["192.168.99.0/24"]
        """,
        encoding="utf-8",
    )
    g = ScopeGuard.from_yaml(yml)
    g.check("192.168.1.1")
    g.check("172.27.0.5")
    g.check("localhost")
    with pytest.raises(ScopeDenied):
        g.check("192.168.99.10")
    with pytest.raises(ScopeDenied):
        g.check("8.8.8.8")


def test_describe_returns_useful_string():
    g = ScopeGuard(allow_cidrs=["10.0.0.0/8"], deny_hosts=["10.0.0.5"])
    desc = g.describe()
    assert "ScopeGuard" in desc
    assert "10.0.0.0/8" in desc
    assert "10.0.0.5" in desc
