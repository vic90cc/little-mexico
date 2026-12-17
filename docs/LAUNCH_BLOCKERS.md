# Pendientes que impiden el lanzamiento público (2026-12-17)

> «Lanzamiento público» = sitio visible para cualquiera + anuncios pagados + reservas reales. Hoy el sitio es **privado** y los cobros están **apagados**.
> **Estado:** ⛔ bloquea · 🟡 en curso · ✅ resuelto. Compuerta técnica: `python3 tools/campaign/build_campaign.py --gate` (G1–G8).

## Legales (necesitan una persona experta; no se declara cumplimiento)
| # | Pendiente | Por qué bloquea | Estado |
|---|---|---|---|
| L1 | **Búsqueda de marca «Little México»** (USPTO, IMPI, tiendas y redes) | Pagar anuncios con un nombre en conflicto es tirar dinero y abre un riesgo de reclamación | ⛔ G1 |
| L2 | **Aviso de privacidad revisado.** El responsable visible es «playlittlemexico» (nombre del proyecto) | La ley mexicana (LFPDPPP) suele pedir identidad **y domicilio** del responsable. Un seudónimo podría no bastar. En EUA (California) revisar CalOPPA (VERIFICAR). Requiere revisión legal antes de captar datos públicamente | ⛔ |
| L3 | **Producto infantil y COPPA.** La landing solo pide datos de adultos (18+), sin cookies ni rastreadores | Confirmar con un abogado que la landing y la futura app cumplen COPPA y las reglas de Meta para anuncios de productos infantiles | ⛔ |
| L4 | **Preventa reembolsable de una app que no existe** (términos ES/EN en BORRADOR) | Hay que confirmar que sea legal cobrar un depósito, cómo se redacta y la política de reembolso de 120 días | ⛔ G5 |
| L5 | **Situación fiscal en México** (contador): alta, facturación de depósitos de clientes extranjeros, IVA y reembolsos | Sin esto no se puede cobrar | ⛔ G5 |
| L6 | **Términos de Stripe** para preventas reembolsables, y la cuenta de Stripe a nombre de quién | Stripe puede retener o cerrar cuentas por preventas | ⛔ G4/G6 |
| L7 | **Derechos del arte** generado con IA (ChatGPT) y su uso comercial; etiqueta de IA en Meta si aplica | Los anuncios usan ese arte | 🟡 A6 |

## Comerciales y operativos
| # | Pendiente | Estado |
|---|---|---|
| C1 | **Sitio público.** Los anuncios no pueden llevar a un sitio privado. Quitar la protección antes del día 1 | ⛔ |
| C2 | Formulario verificado **en producción** con el ZIP corregido: registro visible en el panel y aviso por correo (G3) | ⛔, a la espera de tu prueba |
| C3 | Prueba real de Stripe en modo test (G4) | ⛔ |
| C4 | Aprobación A5 + Payment Link live + prueba de humo con reembolso (G6, G7) | ⛔ |
| C5 | Cuenta de Meta Ads, verificación del IVA y de la categoría de padres de preescolar; anuncios aprobados por Meta; gasto ≤ $600 MXN aprobado (G8) | ⛔ |
| C6 | Revisión de anuncios y arte (A6) | ⛔ |
| C7 | Lista privada de conocidos (`private/known.txt`) antes de que lleguen datos reales | ⏳ 2 min |

## Lo que ya no bloquea
- Formulario en sitio privado: causa raíz corregida (D-037).
- Responsable actualizado.
- Reserva preparada y bloqueada sin A5 (D-036).
- Medición del embudo sin rastreadores (D-037).
- Edad 3–5.
- Una sola fuente de verdad para la campaña.
