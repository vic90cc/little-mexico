# Little México: paquete de revisión v2 (sprint Prelaunch Readiness)

> **Fecha:** 2026-12-17 · **Fase 0:** validación comercial · **Gasto:** $0 MXN · **Publicado:** nada · **Cobros:** ninguno.
> Paquete para una **auditoría independiente**. Generado con `python3 tools/review/build_review_zip.py`.
> El script excluye `.env`, claves, `deploy/site.config.json`, `private/` y exportaciones de leads, y antes de empaquetar busca tokens y correos no sintéticos.
> **Etiquetas:** HECHO (verificado en el repositorio) · HIPÓTESIS (por medir) · PENDIENTE (requiere al fundador).

## Qué es
- **Producto:** Little México (nombre de trabajo) es el **concepto** de una app infantil sobre cultura mexicana y primeras palabras en español, para niños de 3 a 6 años. Su guía es Milo, un ajolote rosa.
- **Comprador:** una persona adulta. Mercado principal: Los Ángeles (EUA); México es el secundario.
- **Modelo previsto:** un mundo gratis y mundos de **pago único** (US$4.99, hipótesis), sin anuncios ni suscripción.
- **La app no existe todavía.** La fase actual valida si hay adultos dispuestos a registrarse, reservar o pagar.
- **Presupuesto:** $5,000 MXN en total, de los cuales ≤ $2,000 van a anuncios. Primera prueba ≤ $600 MXN.

## Cómo abrir la landing
- Abre `03_landing/landing/index.html` en un navegador. Funciona sin servidor y sin internet, en modo `demo`: el formulario no envía nada.
- Variantes:
  - `index.html?lang=en`;
  - `?msg=roots|spanish|nofee&offer=single`;
  - `?utm_campaign=lm_la14_A_raices&utm_content=LA14-A-reel`.
- No usa trackers, cookies ni recursos externos. Las pruebas lo verifican: 0 solicitudes externas.

## Contenido
| Carpeta | Contenido |
|---|---|
| `01_estado/` | PROJECT_STATUS (implementado ≠ diseñado), BACKLOG, DECISIONS (D-001…D-032), SESSION_CHECKPOINT |
| `02_catalogo/` | `catalog.json`: 13 mundos, 12 productos individuales, 5 paquetes, precios USD/MXN (hipótesis), reserva desactivada. También MONETIZATION |
| `03_landing/` | Landing ejecutable con sus recursos (variantes WebP del arte final) |
| `04_capturas_landing/` | ES y EN en escritorio y móvil: inicio y página completa |
| `05_art_packs/` | Resultados reales del importador (dry-run y `--apply`) y capturas de los 4 Art Packs. También el manifiesto y la especificación |
| `06_anuncios_y_videos/` | Imágenes y videos regenerados con el arte final y el logotipo, más el **experimento LA14**: plan, 6 anuncios, 3 Reels y 14 días orgánicos |
| `07_loteria/` | Lotería bilingüe en PDF (**borrador**: «arte en revisión», pendiente de revisión cultural) |
| `08_plan_comercial/` | Plan de negocio, validación (gates), campaña, FinOps, priorización de mundos, mercado y roadmap |
| `09_formulario_y_reserva/` | Estado del formulario (demo / test / live) y de la reserva de US$5 (cobro real deshabilitado). **Evidencia del checkout en modo test** (10 flujos), STRIPE_TEST_MODE y términos bilingües (BORRADOR) |
| `10_bloqueos_y_aprobaciones/` | Lo que solo puede hacer el fundador, en orden, y el **checklist de lanzamiento** |
| `12_cro_movil/` | Antes y después de la landing móvil: mediciones y primera pantalla (D-029) |
| `13_auditoria/` | Auditoría de privacidad infantil, accesibilidad, derechos del arte, seguridad del formulario, coherencia bilingüe y transparencia |
| `11_pruebas/` | Log completo de `scripts/check.sh` del 2026-12-17 y corridas anteriores |

## Resultados de las pruebas (HECHO, 2026-12-17, `11_pruebas/check_completo.log`)
- **`bash scripts/check.sh`:** exit 0.
- **pytest:** 169 aprobadas. Cubren catálogo, analítica (gates D-031), FinOps, priorización, Muse, servidor de prueba, libro de reservas tipo Stripe, importador de arte, build de Netlify y campaña LA14.
- **Landing (Playwright, Chromium):** 56 de 56. Cubren los modos demo, test y live, la tienda parental, el Art Pack, las URL de LA14, el CRO móvil, la auditoría (a11y, privacidad, paridad ES/EN) y el checkout en modo test.
- **Reserva (evidencia reproducible):** `python3 tools/reservations/evidence_test_mode.py` da **10/10 flujos**: pagado, fallido, cancelado, duplicado, reembolso, segundo reembolso rechazado, URL falsificada, firma inválida y evento livemode rechazado.
- **Lógica de compras (Dart):** `dart analyze` sin hallazgos y 35 pruebas aprobadas, con proveedor **simulado**.

## Art Packs (HECHO; detalle en `05_art_packs/`)
| Paquete | Contenido | Resultado |
|---|---|---|
| 1.0 | Milo oficial, favicon, 4 pantallas de concepto, 2 íconos de mundo | Validado (0 errores) e integrado |
| 2.0 | 16 ilustraciones de la lotería (vocabulario D-023) | Validado e integrado |
| 3.0 | 11 íconos de mundo | Validado e integrado. Los 35 slots requeridos son finales |
| 4.0 | Logotipo horizontal + ícono de app | Logotipo integrado. Ícono rechazado por peso (1575 KB > 1500 KB) |
| 4.1 | Ícono de app corregido | Validado (0 errores) e integrado; **solo** `brand.app_icon` (D-032) |

## Criterios de decisión (D-031; VALIDATION_PLAN §0 y §4)
- **No es validación de pago:** impresiones, clics ni registros. **No es ingreso:** las reservas reembolsables (`ingreso_reconocido_usd` = 0).
- **Se mide:** hogares pagadores independientes (confirmados por el procesador y deduplicados), CAC por hogar, conversión, reembolsos e intención por módulo y por paquete.
- **GO a vertical slice:** ≥ 5 hogares verificados + aprobación del fundador. Solo autoriza **un** vertical slice, no los 13 mundos.
- **INCONCLUSO:** menos de 100 clics por prueba. **Nunca** se clasifica como STOP de forma automática.
- **PIVOT:** hay tráfico suficiente y registros, pero pocos pagos. Se cambia una hipótesis.
- **STOP o PAUSA:** ≥ 2 pruebas razonables, 0 hogares y < 20 leads, o un bloqueo legal.
- **Ganador de ángulo en LA14:** CTR de enlace ≥ 1.5× el del segundo, con ≥ 15 clics.

## Limitaciones que el auditor debe conocer
- **Arte:** se generó con IA (ChatGPT) siguiendo una especificación propia. La revisión cultural y de derechos está **pendiente** para parte del arte.
- **Imágenes de la landing:** son **conceptos ilustrados**, no capturas de un juego que funcione. La landing lo dice.
- **Edades:** los anuncios y la landing dicen 3 a 6 años (D-027). Las actividades se diseñan para 3 a 5.
- **Sin cifras de mercado:** no hay métricas reales, ventas, testimonios ni registros. Todas las cifras de mercado y de CPC/CTR son **hipótesis**.
- **Sin verificar:** las políticas de Meta, las categorías de segmentación de padres, el IVA de la cuenta y la disponibilidad de la marca.
- **Sin revisión legal:** el cumplimiento de COPPA, LFPDPPP y las reglas de las tiendas no se ha declarado.

## Preguntas sugeridas para la auditoría
1. ¿La landing y los anuncios son honestos sobre que el producto no existe? ¿Algo puede leerse como engañoso?
2. ¿El experimento LA14 (3 ángulos × $172 MXN) puede responder su pregunta? ¿Qué cambiarías sin subir el presupuesto?
3. ¿Los precios y los paquetes del catálogo son coherentes? ¿La reserva de US$5 está bien planteada?
4. ¿Ves riesgos de privacidad infantil, de políticas de Meta o de propiedad intelectual?
5. ¿Qué bloqueo debería resolverse primero?
