# Auditoría previa al lanzamiento (sprint Prelaunch Readiness)

> 2026-12-17. Revisión hecha por Claude Code con comprobaciones automáticas. **No sustituye** una revisión legal, de accesibilidad experta ni cultural.
> **Estados:** ✅ verificado por prueba · 🟡 parcial · ⏳ pendiente del fundador o de un tercero.

## 1. Privacidad infantil
| Punto | Estado | Evidencia |
|---|---|---|
| Sin cookies, `localStorage` ni `sessionStorage` | ✅ | `tests/landing/audit.test.js` |
| Sin rastreadores, píxeles ni analítica; 0 solicitudes externas | ✅ | `audit.test.js`, `artpack.test.js`, `live.test.js` |
| El formulario no tiene campos sobre niñas o niños (nombre, edad, escuela, teléfono) | ✅ | `audit.test.js` |
| Casilla 18+ y consentimiento obligatorios; marketing opcional y desmarcado; oculto en `live` hasta tener doble opt-in | ✅ | `landing.test.js`, `live.test.js` |
| Comentarios con datos de un menor: se ocultan (regla de paro 8 de LA14) | 📐 procedimiento | `business/campaigns/la-14d/PLAN.md` §6 |
| Reserva: el correo del pagador nunca se guarda en el repo; el registro usa un hash y solo imprime agregados | ✅ | `test_stripe_ledger.py` |
| Cumplimiento legal (COPPA, CCPA/CPRA, LFPDPPP) | ⏳ | No se declara; requiere revisión especializada |

## 2. Accesibilidad (móvil, ES y EN)
| Punto | Estado |
|---|---|
| `lang` correcto (es-MX / en-US), un solo `h1` y enlace para saltar al contenido | ✅ |
| Toda imagen tiene `alt` (vacío si es decorativa); todo campo tiene etiqueta; todo enlace o botón tiene nombre | ✅ |
| Botones de al menos 44 px de alto (incluidos el selector de idioma y el CTA fijo) | ✅ |
| Contraste de texto ≥ 4.5:1 (WCAG AA). **Hallazgo corregido:** la etiqueta «Mundo gratuito» tenía 3.25:1; ahora su fondo es verde #276749 | ✅ |
| `prefers-reduced-motion` desactiva animaciones | ✅ (CSS) |
| Lector de pantalla real (VoiceOver o TalkBack) | ⏳ prueba manual del fundador (5 min) |

## 3. Derechos del arte
| Punto | Estado |
|---|---|
| Procedencia registrada por paquete (`pack.json`: herramienta, fecha, nota de derechos) y metadatos de los PNG eliminados al importar | ✅ |
| Art Pack 4.1: solo `brand.app_icon`. Diferencia máxima con el 4.0 de 1 nivel por canal; ningún otro recurso cambió | ✅ `docs/evidence/art-pack-v4_1/validacion.txt` |
| Revisión cultural y de derechos (A6): pantallas, íconos de mundo, logotipo, ícono de app y 8 ilustraciones de vocabulario | ⏳ fundador |
| Arte generado con IA: revisar si Meta pide etiquetarlo | ⏳ verificar en Ads Manager |
| Marca «Little México»: búsqueda (A8) | ⏳ fundador |

## 4. Seguridad del formulario y del pago
| Punto | Estado |
|---|---|
| CSP estricta: en demo `connect-src 'none'`; en el sitio publicable solo `'self'`, `frame-ancestors 'none'`, `X-Frame-Options: DENY` y `nosniff` | ✅ `build_netlify.py`, `live.test.js` |
| Trampa anti-spam (honeypot) y filtro de spam de Netlify | ✅ / ⏳ (el filtro de Netlify solo se prueba con el sitio publicado) |
| Email con `maxlength=254`; el servidor de prueba valida con lista blanca de campos, límite de tamaño y de frecuencia | ✅ |
| El sitio publicable rechaza enlaces de pago, claves y tokens en su configuración (D-028) | ✅ `test_build_netlify.py` |
| La reserva se confirma con eventos firmados del procesador (HMAC, 5 min, idempotente), nunca por la URL; rechaza `livemode` | ✅ `docs/evidence/stripe-test/flujos.json` |
| Secretos: ninguno en el repo; el ZIP de revisión escanea tokens y correos | ✅ |

## 5. Coherencia bilingüe
| Punto | Estado |
|---|---|
| Mismas claves de texto ES y EN, ninguna vacía | ✅ `audit.test.js` |
| Edad unificada en **3 a 6 años**: landing, anuncios, videos, kit de Muse y documentos públicos (D-027). Las actividades se siguen diseñando para 3–5 | ✅ `test_ad_age_range_matches_landing_d027` |
| Anuncios: versiones solo ES, solo EN y bilingüe para los 3 ángulos (D-030) | ✅ `test_campaign.py` |
| Términos de la reserva en ES y EN | 🟡 borrador (`docs/RESERVATION_TERMS.md`) |

## 6. Transparencia comercial
| Punto | Estado |
|---|---|
| «En desarrollo» y «nada a la venta» en la primera pantalla móvil, en el CTA fijo, en cada anuncio y en cada video | ✅ `cro.test.js`, `test_campaign.py` |
| Precios marcados como experimentales; sin mensualidades; los paquetes solo se venden cuando existen sus mundos | ✅ |
| Sin urgencia, testimonios inventados ni prueba social falsa | ✅ validador de campaña y `cro.test.js` |
| Las pantallas se presentan como «conceptos ilustrados», no como capturas | ✅ `artpack.test.js` |
| Reservas = depósitos reembolsables, no ingresos; los clics y registros no son validación | ✅ VALIDATION_PLAN §0 y §4 |
