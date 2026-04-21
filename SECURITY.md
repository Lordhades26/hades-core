# Política de seguridad

## Versiones con soporte

| Versión | Soportada            |
|---------|----------------------|
| 0.1.x   | ✓ (rama activa)      |

## Reportar una vulnerabilidad

**No abras un issue público** para vulnerabilidades. En su lugar:

1. Envía un email a `combatelamejor@gmail.com` con asunto
   `[SECURITY] hades-core — <breve descripción>`.
2. Incluye:
   - Versión afectada (commit hash o tag).
   - Pasos para reproducir.
   - Impacto estimado (confidencialidad, integridad, disponibilidad).
   - Tu propuesta de fix si la tienes.
3. Espera acuse de recibo en ≤ 72 horas.

## Compromisos del mantenedor

- Respuesta inicial en ≤ 72 horas hábiles.
- Parche o mitigación publicada en ≤ 14 días para issues críticos.
- CVE asignado si aplica, vía MITRE.
- Crédito público al reportero si lo desea.

## Alcance

Cubre vulnerabilidades en:

- El paquete `hades_core` y sus backends shipped (Ollama, Claude, NoOp).
- Los ejemplos `hades_agent.py` y `hades_pro_wrapper.py`.
- El script `install.sh` publicado oficialmente.

Explícitamente fuera de alcance:

- Herramientas de terceros invocadas por el catálogo (nmap, nikto, etc.).
  Reporta a sus proyectos respectivos.
- Configuraciones del usuario que incluyan secretos en `hades.yaml`
  (el módulo `config` lo prohíbe explícitamente; si lo haces, es tu riesgo).
- Uso del agente en sistemas sin autorización — eso no es vulnerabilidad,
  es delito (ver `LICENSE`).

## Secretos y credenciales

- **Nunca** se leen API keys desde YAML. Sólo desde variables de entorno
  con prefijo `HADES_*_API_KEY`.
- Los releases oficiales están firmados con GPG. La huella pública se
  publica en el README.
- `install.sh` verifica checksum SHA-256 antes de ejecutar el payload.
