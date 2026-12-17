# SESSION_CHECKPOINT — Little México

> Léelo **primero** al iniciar cada sesión y actualízalo después de cada incremento relevante (D-021).

**Última actualización:** 2026-12-17 · Recovery V3.1

## Fase actual
**Fase 0 — Validación comercial.** El gate GO **no** se ha superado: no hay pagos ni datos reales. El juego Flutter sigue pausado (`apps/mobile/PAUSED.md`). No se desarrollan mundos nuevos.

## Último checkpoint funcional
- **Commit:** el último de `git log` (Recovery V3.1); el anterior, `f461382`, contiene la revisión de Muse y los videos A2/B2.
- **Árbol:** limpio después del commit.
- **Verificación:** `bash scripts/check.sh` con exit 0.
  - pytest: 102 passed;
  - E2E: 33/33;
  - dart: 35 passed, sin problemas en el análisis.
  - Evidencia: `docs/evidence/test-runs/2026-12-17-recovery/`.

## Tarea en ejecución
Ninguna interrumpida. El Commercial Readiness Sprint V3.0 está completo en la parte que corresponde a Claude; el estado por entregable está en BACKLOG.md. Lo que falta depende del fundador.

## Archivos modificados en el último incremento (Recovery V3.1)
- **Nuevos:**
  - `SESSION_CHECKPOINT.md`;
  - `docs/evidence/test-runs/2026-12-17-recovery/`.
- **Contexto, estado y alcance:**
  - `CLAUDE.md`: contexto vigente y obligación de leer este archivo;
  - `DECISIONS.md`: D-018 sustituida, D-020, D-021;
  - `PROJECT_STATUS.md`, `BACKLOG.md` (tabla V3.0), `NEXT_ACTIONS.md`;
  - `FOUNDER_ACTIONS.md`: Etsy fuera.
- **Muse y pruebas:**
  - `business/muse/reports/*` y `business/muse/input/2026-12-17_respuesta_a_muse.md`: Etsy fuera;
  - `docs/TEST_STRATEGY.md`;
  - `tests/landing/live.test.js`: +2 pruebas con las URLs de la primera tanda.

## Pruebas pendientes (no ejecutables sin el fundador)
- Netlify real: publicación, detección del formulario y correo de notificación.
- Dominio: DNS y HTTPS.
- Teléfonos reales y lector de pantalla.
- Sandbox de las tiendas.

## Bloqueos
- **A1/A2:** faltan el responsable, el correo de contacto y la URL en `deploy/site.config.json`, la cuenta de Netlify y la publicación.
- **A3:** cuenta de Meta Ads, pago y aprobación de la primera tanda.
- **A8:** búsqueda de marca. **A6:** revisión cultural.
- **Muse:** falta su copy final y checklist corregidos según `08_RESPUESTA_A_MUSE.md`.

## Decisiones aprobadas (vigentes)
| Decisión | Contenido |
|---|---|
| D-003 | Piloto en LA |
| D-010 | Formulario y reserva en modo prueba |
| D-011 | Compras únicas por mundo y paquetes; sin suscripción en el MVP |
| D-016 | Netlify, pendiente de A1/A2 |
| D-017 | Modo live solo en `dist/` |
| D-020 | Etsy fuera de Little México |
| D-021 | Este checkpoint |

**Propuesta pendiente de tu aprobación:** D-019, la primera tanda:
- A2-roots-en + B2-words-en, $300 MXN cada uno;
- oferta US$4.99 (`offer=single`), con aviso «en desarrollo»;
- reglas de paro combinadas.

## Presupuesto utilizado
**$0 MXN** de $5,000 (medios: $0 de $2,000). Sin servicios contratados, sin publicación, sin contactos, sin cobros y sin push.

## Autorizaciones pendientes (en orden)
1. A8, búsqueda de marca.
2. A2: responsable y correo del aviso.
3. A1: dominio (opcional, con gasto) y publicación en Netlify.
4. Aprobar D-019 y enviar la respuesta a Muse.
5. A3: Meta Ads, ≤ $600 MXN.
6. A6: revisión cultural.
7. A5: reserva de US$5, más adelante.

## Siguiente acción exacta
- **Fundador:** llenar `deploy/site.config.json` (`controller`, `contact_email`, `site_url`) o dictarle esos 3 datos a Claude.
- **Claude, con esos datos:** ejecutar `python3 tools/deploy/build_netlify.py`, comprobar que `dist/netlify/` se genera sin la franja de vista previa, volver a correr `node --test tests/landing/live.test.js` y entregar `dist/little-mexico-landing-netlify.zip` para que el fundador lo arrastre a Netlify Drop (`docs/LAUNCH_GUIDE.md` §3).
