# ROADMAP.md — HADES Ecosystem

> Ventana Q2 2026 → Q1 2027. Documento vivo. Las fechas son objetivos, no
> compromisos contractuales. Los items marcados **MVP** son bloqueantes
> para la siguiente release; los **stretch** son deseables.

---

## Q2 2026 — consolidación y Pro beta

**Tema:** sacar deuda técnica de Free/Pro y abrir la beta privada de Pro.

### hades-core
- **MVP** Paquete v0.1 publicado en PyPI (actualmente v0.1.0 en GitHub).
- **MVP** CI en GitHub Actions: pytest en Linux + Python 3.10 / 3.12.
- **MVP** Cobertura ≥ 85% en `config`, `scope`, `reasoner`.
- Stretch: soporte `mypy --strict` en todo el paquete.

### HADES Free v1.2
- **MVP** Aplicar Pasos 1-6 de `MIGRATION.md` sobre `hades_local.py`.
- **MVP** Añadir `ScopeGuard` (nueva feature; Free hoy no tiene SAFE_RANGES).
- **MVP** Landing page pública con instalador `curl | bash`.
- Stretch: paquete `apt` no oficial para Ubuntu/Debian.

### HADES Pro v3.1
- **MVP** Migración completa a `hades-core`.
- **MVP** `scope.yaml` declarativo GA (CIDRs + deny).
- **MVP** Plantilla de reporte PDF (vía `pypandoc` o `weasyprint`).
- **MVP** Release de beta privada a 15 early-adopters con precio $9/mes
  vitalicio.
- Stretch: integración Claude API opt-in (ya soportada por el backend,
  falta UX en la CLI).

### Infra / producto
- **MVP** Dominio y landing en producción (Cloudflare Pages o GitHub Pages).
- **MVP** `install.sh` publicado y firmado con GPG.
- Checkout Pro vía Lemon Squeezy (Stretch: onboarding email secuencia).

---

## Q3 2026 — Pro GA + playbooks

**Tema:** llegar a GA comercial de Pro con playbooks reales de compliance.

### Producto
- **MVP** Pro GA: precio público USD 19/mes o USD 190/año.
- **MVP** Pack de playbooks ISO 27001: A.8, A.13, A.14, A.16 con
  mapeo automático entre hallazgos de `fullaudit` y controles.
- **MVP** Persistencia SQLite local de hallazgos (histórico + diffs).
- Modo autónomo con triggers por umbral (no sólo intervalo).
- Stretch: exporter CEF para Splunk / QRadar.

### Comunidad
- Canal Discord o Matrix público.
- 2 streams mensuales mostrando auditorías reales con Pro.
- Blog técnico: 1 post / mes mínimo.

### Técnico
- Test suite de integración con nmap real (GitHub Actions con
  `apt-get install nmap`).
- Docs generadas con `mkdocs-material`.

---

## Q4 2026 — Pro Enterprise piloto

**Tema:** probar el salto a multi-tenant con 2-3 cuentas piloto.

### Producto
- **MVP** Plano de control central (FastAPI + PostgreSQL), desplegable
  on-prem o en cloud single-tenant.
- **MVP** RBAC básico: viewer, operator, auditor, admin.
- **MVP** Audit trail inmutable con hash-chain.
- **MVP** Integración con HashiCorp Vault para secretos (el actual patrón
  `HADES_*_API_KEY` se mantiene como fallback).
- Stretch: SSO SAML / OIDC.

### Piloto
- 2-3 clientes piloto con contrato anual a precio reducido.
- NPS inicial, KPI de reducción de MTTR en auditorías.

---

## Q1 2027 — marketplace y verticales

**Tema:** abrir playbooks como extensiones distribuibles.

- **MVP** Formato `hades-playbook` estandarizado (YAML + scripts Python).
- **MVP** CLI `hades playbook install <url>`.
- Plantillas verticales: banca (PCI DSS), salud (HIPAA), OT (NERC CIP).
- Stretch: "bounty" para contribuciones de la comunidad.

---

## Principios editoriales del roadmap

1. **Compatibilidad hacia atrás** — cualquier release MAJOR conserva la
   CLI de la release anterior por al menos un ciclo.
2. **Single-file friendly** — Free y Pro pueden seguir usándose sin
   adoptar `hades-core` si el usuario no quiere (es opt-in).
3. **Secretos siempre fuera del repo** — ninguna release acepta API keys
   en YAML commiteado; contrato del paquete `hades_core.config`.
4. **Release notes obligatorias** — todo tag con nota pública en
   `CHANGELOG.md`. Sin notas, no hay release.
5. **No romper Free por vender Pro** — features de Pro pueden requerir
   configuración adicional, nunca "degradar" Free.

---

## Lo que está explícitamente fuera del roadmap

- **Agentes "cloud-native" SaaS multi-tenant para Pro** — Pro es
  local-first; sólo Enterprise va a multi-tenant.
- **Detección/respuesta en tiempo real (EDR/XDR completo)** — no es la
  tesis del producto; HADES es *auditor y consejero*, no endpoint protect.
- **Moltbook** — proyecto personal del autor, no forma parte del producto
  HADES y no se documenta aquí.
