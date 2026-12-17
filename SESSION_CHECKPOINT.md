# SESSION_CHECKPOINT — Little México

> Léelo **primero** al iniciar cada sesión y actualízalo después de cada incremento relevante (D-021).

**Última actualización:** 2026-12-17 · ART-6: variantes web ligeras del arte (D-024). Art Pack 2.0 integrado (24 de 35 slots requeridos)

## Fase actual
**Fase 0 — Validación comercial.** El gate GO **no** se ha superado: no hay pagos ni datos reales. El juego Flutter sigue pausado (`apps/mobile/PAUSED.md`). No se desarrollan mundos nuevos.

## Último checkpoint funcional
- **Repositorio:** `vic90cc/radar-competitivo-ai-saas-de-inteligencia-competitiva`, rama `main`, en `/home/user/radar-competitivo-ai-saas-de-inteligencia-competitiva`.
  - Contiene el historial completo de Little México; el README inicial se reemplazó.
  - La carpeta antigua `/home/user/little-mexico` ya no se usa.
- **Commit:** el último de `main` («Variantes web ligeras del arte (ART-6)…»), ya subido.
- **Verificación:** `bash scripts/check.sh` con exit 0: pytest 128, E2E 37/37; `dart analyze` sin hallazgos y `dart test` 35 (con `PATH=/opt/flutter/bin:$PATH`). Evidencia: `docs/evidence/art-6-web-variants/` y `docs/evidence/art-pack-v2/`.

## Tarea en ejecución
Ninguna interrumpida. ART-6 terminado: la landing sirve variantes WebP (arte descargado 7.5 MB → 0.8 MB). **Se espera el Art Pack 3.0** con los 11 íconos de mundo; primero `world.xochimilco.icon`, que hoy muestra el Milo antiguo.

## Archivos del incremento ART-6
- **Código:**
  - `tools/art/assets.py`: `web_src`, `webp_size`, `landing_weight`, el comando `weight`, y `sync` ya sin copiar `final/`;
  - `tools/landing/build_catalog_js.py`: íconos de mundo de 128 px.
- **Generados:**
  - `apps/landing/assets/art/web/*` (13 variantes);
  - se eliminó `apps/landing/assets/art/final/` (eran copias de los originales);
  - `index.html` y `catalog.js`.
- **Pruebas:** `tests/python/test_assets.py` (+4) y `tests/landing/artpack.test.js`.
- **Documentación:** `docs/ARCHITECTURE.md`, `docs/ART_PACK_SPEC.md`, `docs/TEST_STRATEGY.md`, `DECISIONS.md` (D-024) y `CLAUDE.md`.

## Archivos del incremento anterior (Art Pack 2.0)
- **Migración (commit propio):**
  - `tools/art/build_vocab_svgs.py`: lista `LOTERIA`, nota «dalia» y placeholders `nopal.svg` y `piramide.svg`;
  - `content/art/vocab/index.json` (ahora con `asset_id`);
  - `asset_manifest.json`: slots renombrados;
  - `docs/ART_PACK_SPEC.md`, `docs/VISUAL_CONCEPT.md`, `DECISIONS.md` (D-023);
  - `tests/python/test_assets.py` (prueba de vocabulario D-023).
- **Integración:**
  - `content/art/final/vocab/*` (16 PNG) y su copia en la landing; manifiesto (`art_packs[1]`) y `asset_paths.js`; `index.html`;
  - `tools/lead_magnet/build_loteria.py`: `asset_id`, detalle «dalia · dahlia», leyenda «arte en revisión»;
  - regenerados: la lotería (HTML + PDF), `content/ads/*`, `og.png` y `content/video/*`;
  - `tests/landing/artpack.test.js`: vocabulario final; evidencia en `art-pack-v2`.
- **Sin cambios:** `catalog.json`, `catalog.js`, `packages/little_commerce`, la tienda parental y los precios.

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
| D-024 | Variantes web ligeras del arte en la landing (ART-6) |
| D-023 | Vocabulario de la lotería: nopal, pirámide, flor = dalia, casa colonial; cempasúchil reservado para Día de Muertos. Art Pack 2.0 integrado |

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
6. A6: revisión cultural y de derechos. Del Art Pack 2.0 faltan sol, luna, estrella, corazón, maceta, ajolote, aguacate y tortuga.
7. A5: reserva de US$5, más adelante.

## Siguiente acción exacta
- **Si llega el Art Pack 3.0 (íconos de mundo):** `python3 tools/art/assets.py import <zip>`, después `--apply`, regenerar (`build_catalog_js`, lotería, `sync_landing_assets`, `build_ad_stills`, `render.js`), `bash scripts/check.sh`, capturas, commit y push.
- **Si llegan los 3 datos del aviso:** `python3 tools/deploy/build_netlify.py`, luego `node --test tests/landing/live.test.js`, y entregar el ZIP para Netlify Drop.
