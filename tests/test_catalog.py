"""
Tests para hades_core.catalog — catálogo y filtros por edición.
"""

from __future__ import annotations

from hades_core.catalog import (
    CATEGORIES,
    DISTRO_TOOLS,
    TOOL_CATALOG,
    catalog_for_distro,
    tools_by_category,
)


def test_every_tool_has_a_known_category():
    known = set(CATEGORIES.keys())
    for name, meta in TOOL_CATALOG.items():
        assert meta["cat"] in known, f"{name} tiene categoría desconocida"


def test_every_tool_declares_at_least_one_edition():
    for name, meta in TOOL_CATALOG.items():
        eds = meta.get("editions") or []
        assert eds, f"{name} no declara editions"
        assert set(eds).issubset({"free", "pro"})


def test_nmap_is_available_in_free_and_pro_on_all_distros():
    for distro in DISTRO_TOOLS:
        if distro == "debian":
            # debian base tiene nmap
            pass
        assert "nmap" in DISTRO_TOOLS[distro], f"{distro} debería incluir nmap"
    assert "nmap" in catalog_for_distro("ubuntu", "free")
    assert "nmap" in catalog_for_distro("kali", "pro")


def test_pro_has_strictly_more_tools_than_free_on_kali():
    free = catalog_for_distro("kali", "free")
    pro = catalog_for_distro("kali", "pro")
    assert set(free.keys()).issubset(set(pro.keys()))
    assert len(pro) > len(free)


def test_volatility_only_in_pro():
    assert "volatility3" not in catalog_for_distro("kali", "free")
    assert "volatility3" in catalog_for_distro("kali", "pro")


def test_tools_by_category_groups_correctly():
    groups = tools_by_category()
    assert "nmap" in groups["recon"]
    assert "nikto" in groups["web"]
    assert "john" in groups["crack"]
    assert "volatility3" in groups["forensic"]


def test_unknown_distro_returns_empty():
    assert catalog_for_distro("templeos", "pro") == {}
