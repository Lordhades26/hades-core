# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es/1.1.0/).
Versionado [SemVer](https://semver.org/lang/es/).

## [Unreleased]

## [0.1.0] — 2026-04-21

### Added
- **Paquete inicial** `hades_core` v0.1 con seis módulos:
  `config`, `scope`, `catalog`, `system`, `reasoner`, `logging`.
- **Reasoner pluggable** con tres backends shipped:
  - `OllamaReasoner` (default, compat 1:1 con hades_local/pro actuales).
  - `ClaudeReasoner` (opt-in para Pro Enterprise; API key sólo por env).
  - `NoOpReasoner` (determinístico, para CI y modo offline).
- **ScopeGuard** en dos modos:
  - Legacy (prefijos string, compat con `SAFE_RANGES` de Pro v3.0).
  - Declarativo con CIDRs + deny-over-allow cargado desde `scope.yaml`.
- **TOOL_CATALOG** unificado (74 herramientas) + **DISTRO_TOOLS** para
  kali/parrot/purple/ubuntu/debian, con filtro por edición.
- **Config YAML + env overrides** y contrato de secretos *sólo por env*.
- **Agente de referencia** `examples/hades_agent.py` (~400 líneas) con
  comandos `status/scan/recon/audit/fullaudit/ask/tools`.
- **Wrapper de migración** `examples/hades_pro_wrapper.py` probado contra
  scope permitido y denegado.
- **Test suite** 38 tests verdes en pytest, sin requerir Ollama ni red.
- **MIGRATION.md** con guía de adopción en 6 pasos para Free y Pro.
- **PRICING.md** y **ROADMAP.md** con plan comercial a 12 meses.
- Licencia MIT + aviso legal sobre Ley 21.459 (Chile) y Convenio de Budapest.

### Compatibility
- Free v1.1 y Pro v3.0 siguen funcionando sin modificaciones. La adopción
  de `hades-core` es opt-in y mecánica (ver `MIGRATION.md`).

[Unreleased]: https://github.com/Lordhades26/hades-core/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Lordhades26/hades-core/releases/tag/v0.1.0
