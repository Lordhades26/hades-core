# hades-core

Núcleo compartido entre **HADES Free** (`hades_local.py`) y **HADES Pro** (`hades_pro.py`).

Factoriza lo que hoy está duplicado en dos archivos:

| Módulo                      | Reemplaza en código actual                            |
|-----------------------------|--------------------------------------------------------|
| `hades_core.config`         | Constantes hardcodeadas (`OLLAMA_URL`, `HADES_MODEL`, `OLLAMA_TIMEOUT`, `AUTO_INTERVAL`, `LOG_FILE`, `REPORT_DIR`) |
| `hades_core.scope`          | `SAFE_RANGES = [...]` + checks ad-hoc en cada scanner |
| `hades_core.catalog`        | `TOOL_CATALOG` y `DISTRO_TOOLS`                        |
| `hades_core.system`         | Detección manual de distro y `shutil.which` repetido  |
| `hades_core.reasoner`       | Cliente Ollama embebido + lógica de fallback          |
| `hades_core.logging`        | `print()` con códigos ANSI sin estructurar            |

> **Compromiso central:** la CLI de Free y Pro NO cambia. `hades-core` es
> opt-in: cada edición decide cuándo migrar. Coexiste con el código actual
> sin romper reportes, autocomandos ni el modo `--auto`.

## Instalación

```bash
pip install -e ./hades-core             # editable, ideal en desarrollo
# o, una vez publicado:
pip install hades-core
```

Extras opcionales:

```bash
pip install "hades-core[claude]"        # backend Claude API (Pro Enterprise)
pip install "hades-core[dev]"           # pytest + coverage
```

## Uso rápido

```python
from hades_core import load_config, ScopeGuard, get_reasoner

cfg = load_config("./hades.yaml")          # YAML + overrides por env
guard = ScopeGuard.from_yaml("./scope.yaml")
reasoner = get_reasoner(cfg.reasoner)      # ollama | claude | noop

guard.check("192.168.1.1")                 # lanza ScopeDenied si fuera de scope
print(reasoner.complete("Audita el host 192.168.1.1 con puerto 22 abierto"))
```

## Estructura

```
hades-core/
├── pyproject.toml
├── README.md
├── MIGRATION.md
├── examples/
│   ├── hades.yaml
│   └── scope.yaml
├── src/hades_core/
│   ├── __init__.py
│   ├── config/
│   ├── scope/
│   ├── logging/
│   ├── catalog/
│   ├── system/
│   └── reasoner/
│       ├── __init__.py
│       └── backends/
│           ├── ollama.py     ← default (compat Free/Pro actual)
│           ├── claude.py     ← opt-in (Pro Enterprise)
│           └── noop.py       ← determinístico (tests)
└── tests/
    ├── test_catalog.py
    ├── test_config.py
    ├── test_reasoner_noop.py
    └── test_scope.py
```

## Filosofía de diseño

1. **No reescribir Free ni Pro** — la migración es mecánica y por capas.
2. **Single-file friendly** — `hades-core` se importa, no impone framework.
3. **Secretos siempre por env** — nunca en YAML, nunca commiteados.
4. **Backends pluggables** — Ollama por defecto; Claude API existe para el
   Pro Enterprise futuro descrito en la arquitectura de Fase 1.
5. **Scope guard antes que features** — todo módulo activo debe pasar por
   `ScopeGuard.check()` antes de invocar `nmap`, `masscan`, `hydra`, etc.

## Tests

```bash
cd hades-core
python3 -m pytest tests/ -v
```

Los tests no requieren Ollama: el backend `noop` permite validar la
factory y el contrato sin red.

## Licencia

MIT — alineado con HADES Free.
