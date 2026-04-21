# PRICING.md — modelo comercial HADES

> Última actualización: 2026-04-21 · Estado: borrador para validación con usuarios.

HADES es una plataforma de **ciberseguridad autónoma con IA local**. Tres
ediciones, segmentadas por superficie técnica y necesidades de gobierno —
no por features artificialmente capadas.

---

## Edición Free — `HADES Free`

**Audiencia:** estudiantes de ciberseguridad, sysadmins, lab caseros,
auditores que necesitan una herramienta de bolsillo.

| Eje                  | Incluido                                                     |
|----------------------|--------------------------------------------------------------|
| Distribución         | GitHub público, instalación con un comando (`curl \| bash`) |
| Licencia             | MIT                                                          |
| Hosts cubiertos      | Ilimitados, single-host execution                            |
| Catálogo de tools    | Subset (≈ 26 herramientas: nmap, nikto, john, hashcat, …)    |
| Reasoner             | Ollama local (modelo del usuario)                            |
| Reportes             | Markdown a `~/hades_reports/`                                |
| Modo autónomo        | Sí, intervalo configurable                                   |
| Soporte              | Comunidad (GitHub Issues)                                    |
| Telemetría           | Cero                                                         |

**Precio:** USD 0 / siempre. La estrategia es maximizar adopción y semilla
de comunidad. Free NO degrada con el tiempo — es producto, no demo.

---

## Edición Pro — `HADES Pro`

**Audiencia:** consultoras de seguridad, red teams pequeños, MSPs
defensivos, auditores ISO 27001 freelance.

| Eje                     | Incluido                                                  |
|-------------------------|-----------------------------------------------------------|
| Todo lo de Free         | + las extensiones siguientes                              |
| Catálogo de tools       | Superset (≈ 74 herramientas + WiFi + Forense + BlueTeam)  |
| Scope guard declarativo | `scope.yaml` con CIDRs y deny-over-allow                  |
| Playbooks ISO 27001     | Plantillas A.8, A.13, A.14, A.16 con mapeo a hallazgos    |
| Reasoner pluggable      | Ollama + Claude API opcional                              |
| Reportes                | Markdown + PDF + DOCX (export)                            |
| Persistencia            | SQLite local de hallazgos históricos                      |
| Modo autónomo avanzado  | Triggers por umbral, no sólo por intervalo                |
| Soporte                 | Email comercial, SLA respuesta 48h hábiles                |
| Updates                 | Releases mensuales prioritarias                           |
| Telemetría              | Cero (igual que Free)                                     |

**Modelo de precio (propuesto, a validar):**

- **USD 19 / mes** o **USD 190 / año** (2 meses gratis al pagar anual).
- Licencia por usuario único, en hasta 3 máquinas.
- Pago vía Lemon Squeezy / Paddle (handle internacional + Chile).

**Por qué este precio:** está debajo de un Burp Suite Pro (~USD 449/año) y
de un Nessus Pro (~USD 4.000/año), pero por encima del "café gratis" — la
señal de precio filtra usuarios serios y financia el ciclo de releases.

---

## Edición Pro Enterprise — `HADES Pro Enterprise`

**Audiencia:** SOCs internos, equipos de seguridad de empresas reguladas
(banca, energía, salud, gobierno) que necesitan multi-tenant + auditoría.

| Eje                    | Incluido                                                  |
|------------------------|-----------------------------------------------------------|
| Todo lo de Pro         | + las extensiones siguientes                              |
| Multi-tenant           | Plano de control central, agentes desplegados por tenant  |
| RBAC                   | Roles: viewer, operator, auditor, admin                   |
| Audit trail            | Inmutable, exportable a SIEM (CEF, JSON, syslog)          |
| Vault de secretos      | Integración con HashiCorp Vault o AWS Secrets Manager     |
| Reasoner Claude/OpenAI | API enterprise con BAA / DPA                              |
| Reportes               | + dashboards web + scheduled emails                       |
| Compliance helpers     | NIST CSF, CIS Controls, Ley 21.459 (Chile), GDPR          |
| Despliegue             | On-prem o single-tenant cloud (sin multitenancy de Anthropic)|
| Soporte                | SLA 4h hábiles, canal Slack/Teams compartido              |
| Onboarding             | Sesión técnica de 2h + revisión de scope.yaml inicial     |

**Modelo de precio:**

- **Cotización a medida.** Precio piso sugerido USD 1.200 / mes o
  USD 12.000 / año por organización (hasta 3 sedes y 50 hosts auditados).
- Add-ons facturables: hosts adicionales, integración SIEM
  custom, reportes en blanco con marca del cliente.
- Contrato anual mínimo. Descuentos por compromiso 2/3 años.

---

## Tabla resumen

|                      | Free      | Pro            | Pro Enterprise        |
|----------------------|-----------|----------------|------------------------|
| Precio               | $0        | $19/mes        | desde $1.200/mes      |
| Catálogo herramientas| 26        | 74             | 74 + integraciones    |
| Reasoner             | Ollama    | Ollama+Claude  | Ollama+Claude+OpenAI  |
| Scope declarativo    | básico    | sí             | sí + audit trail      |
| Multi-tenant         | no        | no             | sí                    |
| RBAC                 | no        | no             | sí                    |
| Soporte              | comunidad | email 48h      | SLA 4h + Slack        |
| ISO 27001 helpers    | no        | playbooks      | playbooks + dashboards|
| Telemetría           | cero      | cero           | configurable          |
| Licencia             | MIT       | comercial      | comercial             |

---

## Política anti-vendor-lock-in

Todas las ediciones permiten **export completo** de hallazgos en formatos
abiertos (Markdown, JSON, CSV, CEF). Los `scope.yaml` y `hades.yaml` son
archivos legibles que pertenecen al cliente. El reasoner es intercambiable
en cualquier edición — quien hoy paga Pro puede mañana correr 100% offline
sin perder datos ni features.

---

## Lo que NO hacemos

- **No telemetría silenciosa** ni en Free ni en Pro (Enterprise puede
  habilitarla bajo contrato explícito y con auditoría del payload).
- **No "AI tax" oculto.** El precio incluye uso normal del reasoner; los
  costos de tokens del usuario en Claude API son del usuario.
- **No degradación de Free** para empujar a Pro. La estrategia es
  *agregar valor en Pro*, no quitarlo en Free.
- **No spyware en el binario.** Free es código abierto auditable; Pro
  publica hashes de release y se puede compilar desde fuente con licencia.

---

## Roadmap de pricing

- **Q2 2026** — Free GA · Pro beta privada (precios congelados early-adopter $9/mes vitalicios)
- **Q3 2026** — Pro GA al precio público $19/mes
- **Q4 2026** — Pro Enterprise piloto con 2-3 cuentas
- **2027** — Marketplace de playbooks y módulos verticales (banca, salud, OT)
