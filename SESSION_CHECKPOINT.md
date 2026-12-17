# SESSION_CHECKPOINT — Little México

> Léelo **primero** al iniciar cada sesión y actualízalo después de cada incremento relevante (D-021).

**Última actualización:** 2026-12-17 · arquitectura del Art Pack (D-022) · repositorio en GitHub

## Fase actual
**Fase 0 — Validación comercial.** El gate GO **no** se ha superado: no hay pagos ni datos reales. El juego Flutter sigue pausado (`apps/mobile/PAUSED.md`). No se desarrollan mundos nuevos.

## Último checkpoint funcional
- **Repositorio:** `vic90cc/radar-competitivo-ai-saas-de-inteligencia-competitiva`, rama `main`, en `/home/user/radar-competitivo-ai-saas-de-inteligencia-competitiva`.
  - Contiene el historial completo de Little México; el README inicial se reemplazó.
  - La carpeta antigua `/home/user/little-mexico` ya no se usa.
- **Commit:** el último de `main` («Arquitectura de recursos…»), ya subido.
- **Verificación:** `bash scripts/check.sh` con exit 0: pytest 122, E2E 33/33, dart 35. Evidencia: `docs/evidence/test-runs/2026-12-17-art-pack-arch/`.

## Tarea en ejecución
Ninguna interrumpida. **En espera del Little México Art Pack** (ChatGPT, externo; D-022). No se rediseña arte en este repositorio.

## Archivos del último incremento (D-022)
- **Nuevos:**
  - `content/art/asset_manifest.json` (45 slots);
  - `content/art/asset_paths.js` (generado);
  - `tools/art/assets.py`;
  - `tests/python/test_assets.py`;
  - `docs/ART_PACK_SPEC.md`.
- **Modificados para usar asset_id:**
  - `business/catalog/catalog.json` (`art` → `art_id`);
  - `tools/landing/build_catalog_js.py`;
  - `apps/landing/index.html` (`data-asset`);
  - `tools/video/ad.html`, `tools/art/stills.html`;
  - `tools/lead_magnet/build_loteria.py` (además, rutas de fuentes relativas);
  - `tools/art/sync_landing_assets.sh`, `scripts/check.sh`.
- **Documentación:**
  - `CLAUDE.md`, `DECISIONS.md` (D-022), `docs/ARCHITECTURE.md`, `docs/VISUAL_CONCEPT.md`;
  - `.claude/agents/content-creative.md`;
  - `PROJECT_STATUS.md`, `BACKLOG.md` (ART-1…4), `NEXT_ACTIONS.md`.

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
| D-022 | Arte definitivo externo (ChatGPT); recursos por asset_id; el arte actual es placeholder |

**Propuesta pendiente de tu aprobación:** D-019, la primera tanda:
- A2-roots-en + B2-words-en, $300 MXN cada uno;
- oferta US$4.99 (`offer=single`), con aviso «en desarrollo»;
- reglas de paro combinadas.

## Presupuesto utilizado
**$0 MXN** de $5,000 (medios: $0 de $2,000). Sin servicios contratados, sin publicación, sin contactos y sin cobros. Push autorizado solo al repositorio privado del proyecto.

## Autorizaciones pendientes (en orden)
1. A8, búsqueda de marca.
2. A2: responsable y correo del aviso.
3. A1: dominio (opcional, con gasto) y publicación en Netlify.
4. Aprobar D-019 y enviar la respuesta a Muse.
5. A3: Meta Ads, ≤ $600 MXN.
6. A6: revisión cultural.
7. A5: reserva de US$5, más adelante.

## Siguiente acción exacta
- **Si llega el Art Pack:**
  1. `python3 tools/art/assets.py import <zip>` y revisar los errores;
  2. si todo está bien, repetir con `--apply`;
  3. regenerar con `build_catalog_js`, la lotería, `sync_landing_assets`, `build_ad_stills` y `render.js`;
  4. `bash scripts/check.sh`;
  5. capturas para el fundador;
  6. commit y push.
- **Si llegan los 3 datos del aviso:** `python3 tools/deploy/build_netlify.py`, luego `node --test tests/landing/live.test.js`, y entregar el ZIP para Netlify Drop.
