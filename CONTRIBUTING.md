# CONTRIBUTING.md

Gracias por el interés en contribuir a `hades-core`. Este repo es la base
sobre la que se construyen **HADES Free** (open source) y **HADES Pro**
(comercial). Las contribuciones aquí benefician a ambas ediciones.

## Cómo contribuir

### 1. Issues antes que PRs
Para cambios no triviales, abre un issue primero describiendo el problema
o la feature propuesta. Eso ahorra rework si la dirección no es la
esperada.

### 2. Fork + feature branch
```bash
git clone https://github.com/<tu-fork>/hades-core.git
cd hades-core
git checkout -b feature/nombre-descriptivo
```

### 3. Setup local
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

### 4. Lint y formato
- Código Python 3.8+ compatible (Free corre en WSL con versiones viejas).
- Indentación 4 espacios. Line length ≤ 100. Docstrings en español.
- Usa `ruff check .` y `ruff format .` antes de abrir PR.

### 5. Tests obligatorios
- **Todo** módulo nuevo requiere tests unitarios en `tests/`.
- Si tu cambio toca `scope`, `config` o `reasoner`, la cobertura de esos
  módulos debe permanecer ≥ 85%.
- Los tests **no deben** requerir red, Ollama, ni acceso a GitHub. Usa el
  backend `noop` del reasoner para simular LLM.

### 6. Commits
- Usa presente imperativo: "add X" no "added X".
- Un commit = una idea lógica. Squash cuando tenga sentido.
- Referencia issues: `Fixes #42`, `Related to #17`.

### 7. Pull Request
- Título claro: `[scope] añade soporte de IPv6 en ScopeGuard`
- Descripción: qué cambia, por qué, cómo se probó, breaking changes.
- Marca como draft si aún no está listo.

## Qué NO aceptamos

- **Dependencias nuevas sin justificación.** `hades-core` usa sólo
  stdlib + PyYAML. Toda dependencia adicional debe defenderse en el PR.
- **Código que requiere servicios cloud en CI** (excepto Claude API
  en tests opcionales marcados con `@pytest.mark.cloud`).
- **Secretos commiteados.** Ningún YAML puede contener API keys —
  regla del módulo `config`.
- **Features que sólo sirven a Moltbook u otros proyectos externos**
  del autor. `hades-core` sirve a Free y Pro.
- **Rompimiento de compatibilidad sin release MAJOR** (ver ROADMAP.md).

## Código de conducta

Ver `CODE_OF_CONDUCT.md`. En resumen: sé respetuoso, asume buena fe,
ataca ideas no personas.

## Licencia

Al enviar un PR aceptas que tu contribución se licencie bajo MIT (ver
`LICENSE`).

## Contacto

- Issues: https://github.com/Lordhades26/hades-core/issues
- Email: combatelamejor@gmail.com
- Twitter/X: @LordHades268
