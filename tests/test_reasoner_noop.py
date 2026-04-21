"""
Tests para hades_core.reasoner — usando el backend NoOp para no requerir
Ollama ni red durante CI.
"""

from __future__ import annotations

import pytest

from hades_core.reasoner import (
    Reasoner,
    ReasonerError,
    ReasonerResponse,
    get_reasoner,
)


def test_factory_resolves_noop():
    r = get_reasoner({"backend": "noop"})
    assert isinstance(r, Reasoner)
    assert r.name == "noop"
    assert r.health() is True


def test_factory_unknown_backend_raises():
    with pytest.raises(ReasonerError):
        get_reasoner({"backend": "deepseek-quantum"})


def test_noop_complete_returns_text():
    r = get_reasoner({"backend": "noop"})
    out = r.complete("Hola HADES")
    assert isinstance(out, str)
    assert "Hola HADES" in out
    assert "NOOP-REASONER" in out


def test_noop_complete_detailed_includes_metadata():
    r = get_reasoner({"backend": "noop"})
    resp = r.complete_detailed("Audita 192.168.1.1", context="puerto 22 abierto")
    assert isinstance(resp, ReasonerResponse)
    assert resp.backend == "noop"
    assert resp.fallback_used is False
    assert resp.latency_ms == 0


def test_noop_canned_response():
    r = get_reasoner({"backend": "noop", "canned_response": "RESPUESTA FIJA"})
    assert r.complete("cualquier prompt") == "RESPUESTA FIJA"


def test_noop_is_deterministic_on_same_input():
    r = get_reasoner({"backend": "noop"})
    a = r.complete("audita 10.0.0.1")
    b = r.complete("audita 10.0.0.1")
    assert a == b


def test_noop_changes_hash_on_different_input():
    r = get_reasoner({"backend": "noop"})
    a = r.complete("audita 10.0.0.1")
    b = r.complete("audita 10.0.0.2")
    assert a != b


# ---- alias del factory ----------------------------------------------------

@pytest.mark.parametrize("alias", ["noop", "stub", "fake", "test"])
def test_noop_aliases(alias):
    r = get_reasoner({"backend": alias})
    assert r.name == "noop"


# ---- ollama no se construye sin red, pero la factory sí ------------------

def test_ollama_factory_does_not_call_network():
    """Construir el backend Ollama no debe hacer red — sólo prepara estado."""
    r = get_reasoner({"backend": "ollama", "url": "http://127.0.0.1:1/api/generate"})
    assert r.name == "ollama"
    # health() puede devolver False sin Ollama corriendo, pero NO debe lanzar.
    assert r.health() in (True, False)
