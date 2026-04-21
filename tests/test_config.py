"""
Tests para hades_core.config — carga YAML + overrides por env + secretos.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from hades_core.config import Config, ConfigError, load_config, DEFAULTS


def test_defaults_when_no_file_no_env():
    cfg = load_config(None)
    assert cfg.edition == DEFAULTS["edition"]
    assert cfg.auto_interval == DEFAULTS["auto_interval"]
    assert cfg.reasoner["backend"] == "ollama"
    assert cfg.source is None


def test_yaml_overrides_defaults(tmp_path: Path):
    yml = tmp_path / "hades.yaml"
    yml.write_text(
        """
edition: pro
auto_interval: 60
reasoner:
  backend: noop
  model: pytest-model
        """,
        encoding="utf-8",
    )
    cfg = load_config(yml)
    assert cfg.edition == "pro"
    assert cfg.auto_interval == 60
    assert cfg.reasoner["backend"] == "noop"
    assert cfg.reasoner["model"] == "pytest-model"
    # Los defaults que no fueron sobreescritos siguen presentes.
    assert cfg.reasoner["temperature"] == DEFAULTS["reasoner"]["temperature"]
    assert cfg.source == yml


def test_env_overrides_yaml(tmp_path: Path, monkeypatch):
    yml = tmp_path / "hades.yaml"
    yml.write_text(
        "edition: free\nreasoner:\n  backend: ollama\n  model: HADES-AUTO\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("HADES_EDITION", "pro")
    monkeypatch.setenv("HADES_REASONER_BACKEND", "noop")
    monkeypatch.setenv("HADES_REASONER_TIMEOUT", "5")

    cfg = load_config(yml)
    assert cfg.edition == "pro"
    assert cfg.reasoner["backend"] == "noop"
    assert cfg.reasoner["timeout"] == 5      # coerced int


def test_invalid_yaml_raises(tmp_path: Path):
    yml = tmp_path / "broken.yaml"
    yml.write_text("edition: : :\n", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(yml)


def test_yaml_must_be_mapping(tmp_path: Path):
    yml = tmp_path / "list.yaml"
    yml.write_text("- foo\n- bar\n", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(yml)


def test_secret_only_from_env(monkeypatch):
    monkeypatch.delenv("HADES_TEST_SECRET", raising=False)
    assert Config.secret("HADES_TEST_SECRET") is None
    monkeypatch.setenv("HADES_TEST_SECRET", "shh")
    assert Config.secret("HADES_TEST_SECRET") == "shh"


def test_as_dict_does_not_leak_source(tmp_path: Path):
    yml = tmp_path / "hades.yaml"
    yml.write_text("edition: pro\n", encoding="utf-8")
    cfg = load_config(yml)
    d = cfg.as_dict()
    assert "source" not in d
    assert isinstance(d["reports_dir"], str)


def test_hades_config_env_pointer(tmp_path: Path, monkeypatch):
    yml = tmp_path / "hades.yaml"
    yml.write_text("edition: pro\n", encoding="utf-8")
    monkeypatch.setenv("HADES_CONFIG", str(yml))
    cfg = load_config()        # sin pasar path
    assert cfg.edition == "pro"
    assert cfg.source == yml
