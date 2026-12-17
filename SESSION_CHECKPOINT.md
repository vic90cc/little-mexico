# SESSION_CHECKPOINT — Little México

> Léelo **primero** al iniciar cada sesión y actualízalo después de cada incremento relevante (D-021).

**Última actualización:** 2026-12-17 · Art Pack 1.0 integrado (parcial, 8 de 35 slots requeridos)

## Fase actual
**Fase 0 — Validación comercial.** El gate GO **no** se ha superado: no hay pagos ni datos reales. El juego Flutter sigue pausado (`apps/mobile/PAUSED.md`). No se desarrollan mundos nuevos.

## Último checkpoint funcional
- **Repositorio:** `vic90cc/radar-competitivo-ai-saas-de-inteligencia-competitiva`, rama `main`, en `/home/user/radar-competitivo-ai-saas-de-inteligencia-competitiva`.
  - Contiene el historial completo de Little México; el README inicial se reemplazó.
  - La carpeta antigua `/home/user/little-mexico` ya no se usa.
- **Commit:** el último de `main` («Integrar Little México Art Pack 1.0…»), ya subido.
- **Verificación:** `bash scripts/check.sh` con exit 0: pytest 123, E2E 37/37, dart 35. Evidencia: `docs/evidence/art-pack-v1/`.

## Tarea en ejecución
Ninguna interrumpida. El Art Pack 1.0 quedó integrado: Milo oficial, favicon, 4 pantallas de concepto e íconos de *Mi pueblito mágico* y *La cocina de la abuela*. **Se espera la siguiente entrega del Art Pack:** 27 slots requeridos pendientes (16 de vocabulario y 11 íconos de mundos). Prioridad: `world.xochimilco.icon` y `vocab.ajolote`, que hoy muestran el Milo antiguo.

## Archivos del último incremento (Art Pack 1.0)
- **Arte y manifiesto:** `content/art/final/**` (8 PNG) y `apps/landing/assets/art/final/**`; `content/art/asset_manifest.json` (8 slots `final`, `art_packs[0]`) y `asset_paths.js`.
- **Landing:**
  - `apps/landing/index.html`: src, favicon y etiqueta «Concepto ilustrado» ×4;
  - `app.js`: aclaración de que las pantallas no son capturas y texto alternativo de Milo con poncho;
  - `styles.css`: `.concept-tag`;
  - `catalog.js`: 2 rutas derivadas.
- **Regenerados:** `content/ads/*`, `og.png`, `content/video/*` (los 4), la lotería (HTML + PDF).
- **Herramientas:** `tools/video/render.js` (por defecto genera los 4 videos).
- **Pruebas y documentación:**
  - `tests/python/test_assets.py` y `tests/landing/artpack.test.js` (nuevo);
  - `docs/VISUAL_CONCEPT.md` (Milo oficial), `docs/ART_PACK_SPEC.md`, `docs/TEST_STRATEGY.md`;
  - `PROJECT_STATUS.md`, `BACKLOG.md` (ART-2…6).
- **Sin cambios:** `catalog.json`, `packages/little_commerce` y la tienda parental.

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
| D-022 | Arte definitivo externo (ChatGPT); recursos por asset_id. Art Pack 1.0 integrado (Milo oficial aprobado por el fundador) |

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
- **Si llega el Art Pack 1.1+:** `python3 tools/art/assets.py import <zip>`, después `--apply`, regenerar (`build_catalog_js`, lotería, `sync_landing_assets`, `build_ad_stills`, `render.js`), `bash scripts/check.sh`, capturas, commit y push.
- **Si el fundador aprueba ART-6:** generar versiones web ligeras del arte al sincronizar, sin tocar el manifiesto ni la lógica.
- **Si llegan los 3 datos del aviso:** `python3 tools/deploy/build_netlify.py`, luego `node --test tests/landing/live.test.js`, y entregar el ZIP para Netlify Drop.
