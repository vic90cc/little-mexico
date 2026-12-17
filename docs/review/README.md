# Little México: paquete para la revisión previa al lanzamiento

> **Fecha:** 2026-12-17 · **Fase 0:** validación comercial · **Gasto:** $0 MXN · **Publicado:** nada · **Cobros:** ninguno.
> Paquete para una **auditoría independiente**. Generado con `python3 tools/review/build_review_zip.py`.
> El script excluye `.env`, claves, `deploy/site.config.json`, `private/` y exportaciones de leads, y antes de empaquetar busca tokens y correos no sintéticos.
> **Etiquetas:** HECHO (verificado en el repositorio) · HIPÓTESIS (por medir) · PENDIENTE (requiere al fundador).

## Qué es
- **Producto:** Little México (nombre de trabajo) es el **concepto** de una app infantil sobre cultura mexicana y primeras palabras en español, para niños de 3 a 5 años (hasta 6). Su guía es Milo, un ajolote rosa.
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
| `01_estado/` | PROJECT_STATUS (implementado ≠ diseñado), BACKLOG, DECISIONS (D-001…D-026), SESSION_CHECKPOINT |
| `02_catalogo/` | `catalog.json`: 13 mundos, 12 productos individuales, 5 paquetes, precios USD/MXN (hipótesis), reserva desactivada. También MONETIZATION |
| `03_landing/` | Landing ejecutable con sus recursos (variantes WebP del arte final) |
| `04_capturas_landing/` | ES y EN en escritorio y móvil: inicio y página completa |
| `05_art_packs/` | Resultados reales del importador (dry-run y `--apply`) y capturas de los 4 Art Packs. También el manifiesto y la especificación |
| `06_anuncios_y_videos/` | Imágenes y videos regenerados con el arte final y el logotipo, más el **experimento LA14**: plan, 6 anuncios, 3 Reels y 14 días orgánicos |
| `07_loteria/` | Lotería bilingüe en PDF (**borrador**: «arte en revisión», pendiente de revisión cultural) |
| `08_plan_comercial/` | Plan de negocio, validación (gates), campaña, FinOps, priorización de mundos, mercado y roadmap |
| `09_formulario_y_reserva/` | Estado del formulario (demo / test / live) y de la reserva de US$5 (no activa) |
| `10_bloqueos_y_aprobaciones/` | Lo que solo puede hacer el fundador, en orden |
| `11_pruebas/` | Log completo de `scripts/check.sh` del 2026-12-17 y corridas anteriores |

## Resultados de las pruebas (HECHO, 2026-12-17, `11_pruebas/check_completo.log`)
- **pytest:** 149 aprobadas. Cubren catálogo, analítica, FinOps, priorización, Muse, servidor de prueba, importador de arte y campaña LA14.
- **Landing (Playwright, Chromium):** 49 de 49. Cubren los modos demo, test y live, la tienda parental, el Art Pack y las 6 URL de LA14 en es-MX y en-US.
- **Lógica de compras (Dart):** `dart analyze` sin hallazgos y 35 pruebas aprobadas, con proveedor **simulado**.

## Art Packs (HECHO; detalle en `05_art_packs/`)
| Paquete | Contenido | Resultado |
|---|---|---|
| 1.0 | Milo oficial, favicon, 4 pantallas de concepto, 2 íconos de mundo | Validado (0 errores) e integrado |
| 2.0 | 16 ilustraciones de la lotería (vocabulario D-023) | Validado e integrado |
| 3.0 | 11 íconos de mundo | Validado e integrado. Los 35 slots requeridos son finales |
| 4.0 | Logotipo horizontal + ícono de app | Logotipo integrado. **Ícono de app rechazado** por peso (1575 KB > 1500 KB) |

## Criterios GO / PIVOT / STOP (VALIDATION_PLAN §4 y LA14 §7)
- **GO** (desbloquea el desarrollo del juego): **≥ 5 hogares independientes pagan o reservan** por una vía aprobada, con recibos del procesador, **más la aprobación del fundador**.
- **PIVOT:** hay clics o registros pero pocos pagos, o surge una objeción clara (precio, preferencia por el español, por imprimibles o por el pago único). Se cambia **una** hipótesis y se repite.
- **STOP o PAUSA:** después de dos pruebas razonables no hay pagos ni señales convincentes, o aparece un bloqueo legal. Cero pagos con poco tráfico es un resultado **inconcluso**.
- **Sin cobro activo:** el resultado se etiqueta «interés, no validación pagada».
- **Ganador de ángulo en LA14:** CTR de enlace ≥ 1.5× el del segundo, con ≥ 15 clics. Si no, «sin ganador claro».

## Limitaciones que el auditor debe conocer
- **Arte:** se generó con IA (ChatGPT) siguiendo una especificación propia. La revisión cultural y de derechos está **pendiente** para parte del arte.
- **Imágenes de la landing:** son **conceptos ilustrados**, no capturas de un juego que funcione. La landing lo dice.
- **Edades:** los anuncios de LA14 dicen 3–6 años y la landing 3–5. Está pendiente que el fundador decida.
- **Sin cifras de mercado:** no hay métricas reales, ventas, testimonios ni registros. Todas las cifras de mercado y de CPC/CTR son **hipótesis**.
- **Sin verificar:** las políticas de Meta, las categorías de segmentación de padres, el IVA de la cuenta y la disponibilidad de la marca.
- **Sin revisión legal:** el cumplimiento de COPPA, LFPDPPP y las reglas de las tiendas no se ha declarado.

## Preguntas sugeridas para la auditoría
1. ¿La landing y los anuncios son honestos sobre que el producto no existe? ¿Algo puede leerse como engañoso?
2. ¿El experimento LA14 (3 ángulos × $172 MXN) puede responder su pregunta? ¿Qué cambiarías sin subir el presupuesto?
3. ¿Los precios y los paquetes del catálogo son coherentes? ¿La reserva de US$5 está bien planteada?
4. ¿Ves riesgos de privacidad infantil, de políticas de Meta o de propiedad intelectual?
5. ¿Qué bloqueo debería resolverse primero?
