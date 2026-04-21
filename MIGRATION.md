# MIGRATION.md — adopción de `hades-core` en Free y Pro

Esta guía describe **cómo migrar** `hades_local.py` (Free v1.1) y
`hades_pro.py` (Pro v3.0) para apoyarse en `hades-core` **sin romper la CLI
ni los reportes existentes**. La estrategia es por capas: cada paso es
independiente, deja el binario funcionando y puede mergerarse solo.

> **Regla de oro:** si una sesión de migración no termina con
> `python3 hades_local.py status` y `python3 hades_pro.py status`
> imprimiendo lo mismo que antes, hay que volver atrás.

---

## Resumen — orden recomendado

| Paso | Toca                     | Riesgo | Esfuerzo | Beneficio                       |
|------|--------------------------|--------|----------|---------------------------------|
| 1    | Config (constantes top)  | bajo   | 30 min   | YAML + env overrides            |
| 2    | Reasoner (Ollama)        | bajo   | 1 h      | fallback uniforme, Claude futuro|
| 3    | Catalog (tools)          | nulo   | 30 min   | menos duplicación               |
| 4    | System (distro/which)    | nulo   | 30 min   | un solo punto de detección      |
| 5    | Scope guard              | medio  | 1–2 h    | red de seguridad uniforme       |
| 6    | Logging                  | bajo   | 30 min   | archivos rotados, niveles       |

Total estimado: **~5 horas para Pro, ~3 horas para Free**, en sprints
discretos. No requiere downtime ni breaking changes para el usuario final.

---

## Paso 1 — Config (constantes hardcodeadas → YAML + env)

### Diff conceptual sobre `hades_pro.py`

```diff
- # ─── CONFIG ──────────────────────────────────────────────────────────────────
- HADES_VERSION  = "PRO-3.0"
- OLLAMA_URL     = "http://172.27.64.1:11434/api/generate"
- HADES_MODEL    = "HADES-AUTO"
- FALLBACK_MODEL = "qwen2.5:7b"
- LOG_FILE       = "/tmp/hades_pro.log"
- REPORT_DIR     = Path.home() / "hades_pro_reports"
- OLLAMA_TIMEOUT = 180
- AUTO_INTERVAL  = 1800
- SAFE_RANGES    = ["192.168.","10.","172.16.", ...]
+ # ─── CONFIG ──────────────────────────────────────────────────────────────────
+ from hades_core import load_config
+
+ HADES_VERSION = "PRO-3.0"
+ _CFG = load_config(os.environ.get("HADES_CONFIG"))   # opcional: ./hades.yaml
+
+ OLLAMA_URL     = _CFG.reasoner["url"]
+ HADES_MODEL    = _CFG.reasoner["model"]
+ FALLBACK_MODEL = _CFG.reasoner["fallback_model"]
+ OLLAMA_TIMEOUT = _CFG.reasoner["timeout"]
+ LOG_FILE       = _CFG.logging["file"]
+ REPORT_DIR     = _CFG.reports_dir
+ AUTO_INTERVAL  = _CFG.auto_interval
+ # SAFE_RANGES sigue existiendo durante la migración — se elimina en el Paso 5.
+ SAFE_RANGES    = ["192.168.","10.","172.16.","172.17.","172.18.",
+                   "172.19.","172.20.","172.27.","127.","localhost"]
```

### Verificación

```bash
# Sin YAML ni env: debe comportarse igual que la versión hardcoded.
python3 hades_pro.py status

# Con YAML: cambia URL/modelo sin tocar código.
HADES_CONFIG=./examples/hades.yaml python3 hades_pro.py status

# Override puntual sin tocar YAML.
HADES_REASONER_BACKEND=noop python3 hades_pro.py ask "test"
```

---

## Paso 2 — Reasoner (cliente Ollama embebido → backend pluggable)

### Antes (resumen)

```python
def _ollama_call(self, prompt):
    payload = {"model": HADES_MODEL, "prompt": prompt, "stream": False}
    for attempt in (1, 2):
        try:
            r = requests.post(OLLAMA_URL, json=payload, timeout=OLLAMA_TIMEOUT)
            return r.json()["response"]
        except Exception:
            if attempt == 2:
                payload["model"] = FALLBACK_MODEL
                ...
```

### Después

```python
from hades_core import get_reasoner
self._reasoner = get_reasoner(_CFG.reasoner)

def _ollama_call(self, prompt):
    return self._reasoner.complete(prompt)
```

Toda la lógica de retry + fallback + URL vive en
`hades_core.reasoner.backends.ollama.OllamaReasoner`. El comportamiento
visible al usuario es idéntico, pero ahora cambiar a Claude o NoOp es
flipping un valor en YAML/env, no editar código.

### Verificación

```bash
# Modo offline determinístico — útil para demos sin GPU.
HADES_REASONER_BACKEND=noop python3 hades_pro.py audit 192.168.1.1
```

---

## Paso 3 — Catalog (TOOL_CATALOG / DISTRO_TOOLS → import)

```diff
- TOOL_CATALOG = {
-   "nmap": {"cat":"recon","desc":"Escaner de red y puertos"},
-   ...
- }
- DISTRO_TOOLS = { "kali": [...], "parrot": [...], ... }
+ from hades_core import TOOL_CATALOG, DISTRO_TOOLS, catalog_for_distro
```

Las funciones que iteraban sobre estas constantes (vista `tools`,
sugerencias de instalación) no cambian — los nombres y la forma del dict
son retrocompatibles.

---

## Paso 4 — System (detección de distro y herramientas)

```diff
- def detect_distro():
-     try:
-         with open("/etc/os-release") as f: ...
-     except: ...
-
- def detect_tools(tools_list):
-     return {t: shutil.which(t) for t in tools_list}
+ from hades_core import detect_distro, detect_tools
+ from hades_core.system import collect as collect_system
+
+ # Nuevo: snapshot completo en una llamada.
+ sysinfo = collect_system()
+ # sysinfo.distro, sysinfo.in_wsl, sysinfo.tools, sysinfo.available()
```

---

## Paso 5 — Scope guard (riesgo medio: cambia comportamiento defensivo)

### Antes — checks puntuales repartidos por las clases NetScanner/WifiScanner

```python
if not any(target.startswith(r) for r in SAFE_RANGES):
    print(f"{C.RED}Target fuera de SAFE_RANGES{C.RESET}")
    return
```

### Después — guard centralizado, lanza excepción tipada

```python
from hades_core import ScopeGuard, ScopeDenied

# Construido una vez al iniciar la sesión.
self.scope = (
    ScopeGuard.from_yaml(_CFG.scope["file"])
    if _CFG.scope.get("file") else
    ScopeGuard.legacy(SAFE_RANGES)             # compat 1:1 con el array actual
)

def scan_host(self, target):
    try:
        self.scope.check(target)
    except ScopeDenied as e:
        log.warning("Scope denied: %s", e)
        return
    # ... ejecutar nmap / masscan / hydra ...
```

### Verificación

Cubierto por `tests/test_scope.py`: los prefijos legacy se mantienen
funcionales, y `from_yaml` permite políticas más expresivas (CIDRs +
deny). Cualquier escaneo activo debe pasar por `scope.check()` antes de
invocar herramientas externas.

---

## Paso 6 — Logging

```diff
- def log(msg): print(f"[{datetime.now()}] {msg}"); open(LOG_FILE,"a").write(...)
+ from hades_core import get_logger
+ log = get_logger("hades-pro", level=_CFG.logging["level"], file=_CFG.logging["file"])
+ log.info("scan iniciado en %s", target)
```

`get_logger` es idempotente: importarlo desde varios módulos no duplica
handlers ni rota el archivo más de la cuenta.

---

## Wrapper de ejemplo — `examples/hades_pro_wrapper.py`

Ver `examples/hades_pro_wrapper.py` para un patrón completo: una clase
fina sobre `HadesEngine` que delega config, reasoner y scope a
`hades-core` mientras los métodos `scan/recon/fullaudit` siguen
exactamente igual que en el archivo original.

---

## Checklist de migración (por edición)

### HADES Free (`hades_local.py`)
- [ ] Paso 1 — Config (las 7 constantes top-level)
- [ ] Paso 2 — Reasoner (un solo método `_ollama_call`)
- [ ] Paso 3 — Catalog (Free usa subset, filtrar con `catalog_for_distro(distro, "free")`)
- [ ] Paso 4 — System
- [ ] Paso 5 — Scope (Free hoy NO tiene SAFE_RANGES — añadir el guard es nueva feature)
- [ ] Paso 6 — Logging
- [ ] Bump versión a `1.2`, tag, push.

### HADES Pro (`hades_pro.py`)
- [ ] Paso 1 — Config
- [ ] Paso 2 — Reasoner
- [ ] Paso 3 — Catalog (Pro usa el superset)
- [ ] Paso 4 — System (reemplazar parsing manual de `/etc/os-release`)
- [ ] Paso 5 — Scope (reemplazar SAFE_RANGES por `ScopeGuard.legacy`/`from_yaml`)
- [ ] Paso 6 — Logging
- [ ] Bump versión a `3.1`, tag.

---

## Qué NO migra `hades-core`

Por diseño, estas piezas siguen viviendo en `hades_local.py` /
`hades_pro.py`:

- Los **scanners concretos** (`NetScanner`, `WifiScanner`, `BlueTeam`,
  `Forensics`) — son específicos del dominio de cada edición.
- El **shell interactivo** y las plantillas de reporte Markdown.
- El **modo `--auto`** (loop con `time.sleep(AUTO_INTERVAL)`).
- El **build_pendrive.sh** y todo lo de packaging Linux portable.

`hades-core` provee la *plataforma*; las ediciones siguen siendo el
*producto*.
