# Monetización — compras únicas por mundo y paquetes (modelo v2)

**Estado:** diseñado e implementado como **lógica de dominio simulada** (`packages/little_commerce`, 35 pruebas). No hay cuentas de tienda, productos registrados ni compras reales. Decisión: DECISIONS.md D-011.

## 1. Modelo
| Producto | Contenido | USD | MXN | Estado de venta |
|---|---|---:|---:|---|
| Free Explorer | *Mi pueblito mágico* (≈12 actividades), Milo, pasaporte básico, panel parental | 0 | 0 | En prototipo, sin publicar |
| Mundo individual | 1 mundo (12–20 actividades) | 4.99 | 89 | Próximamente |
| Explorer Bundle | 2 mundos | 8.99 | 159 | Próximamente |
| Family Bundle | 3 mundos | 12.99 | 229 | Próximamente |
| Mexican Adventures Collection | 6 mundos | 22.99 | 399 | Próximamente |
| Grand Mexico Collection | 12 mundos | 39.99 | 699 | Próximamente |

Todos los precios son **HIPÓTESIS** y viven solo en `business/catalog/catalog.json`. El precio real lo devuelve la tienda localizada. Hoy **nada se vende**: ningún mundo premium está `released`.

La suscripción queda fuera del MVP. `rules.subscriptions_enabled: false`; el experimento E solo pregunta preferencia en el formulario y nunca cobra.

## 2. Principios (regla `.claude/rules/monetization.md`)
Descarga gratis; lo comprado no caduca; sin anuncios, monedas virtuales, loot boxes, consumibles de presión ni temporizadores comerciales; compras solo en el área parental; restauración obligatoria; offline; el progreso no depende de compras; ningún producto promete mundos futuros.

## 3. Investigación de tiendas: paquetes y contenido ya adquirido
Consultado el 2026-12-17. HECHO = documentación oficial; lo demás se marca.

| Tema | Hallazgo | Tipo | Fuente |
|---|---|---|---|
| Apple «Complete My Bundle» | El precio prorrateado por lo ya comprado aplica a **paquetes de apps** en la App Store, no a compras dentro de la app. | HECHO | https://developer.apple.com/app-store/app-bundles/ |
| Paquetes IAP en Apple | Un paquete dentro de la app se modela como otro **no consumible de precio fijo**; StoreKit no ofrece precios por propiedad previa. | HECHO (foros de desarrolladores de Apple; sin contradicción en docs oficiales) | https://developer.apple.com/forums/thread/30725 · https://developer.apple.com/forums/thread/129272 |
| Créditos o «tokens» para descontar | Equivale a una moneda virtual; contradice nuestros principios y es riesgoso en revisión infantil. | Decisión propia | — |
| Google Play: productos únicos | Desde 2025 un producto único puede tener **varias opciones de compra y ofertas** (descuentos, pre-pedido) con Play Billing Library 8. | HECHO | https://developer.android.com/google/play/billing/one-time-product-multi-purchase-options-offers · https://android-developers.googleblog.com/2025/07/new-tools-to-help-drive-success-for-one-time-products.html |
| Google: precio según compras previas | No se encontró un mecanismo documentado que ajuste el precio de un paquete según lo que el usuario ya posee. | PENDIENTE verificar en consola | — |
| Family Sharing (Apple) | Los no consumibles se pueden compartir si se habilita por producto; la app debe manejar revocaciones y restauraciones. | HECHO | https://developer.apple.com/documentation/storekit/supporting-family-sharing-in-your-app |

**Conclusión:** solo se usan paquetes de precio fijo. El problema del doble pago se resuelve con **diseño del área parental**, no con precios dinámicos.

## 4. Prevención de compras duplicadas (implementado en `purchase_advisor.dart`)
1. Se calcula qué mundos del paquete ya tiene la familia (entitlements) y cuáles son nuevos.
2. Etiquetas: Disponible / Adquirido / Incluido en este paquete / Próximamente.
3. Si el paquete no aporta mundos nuevos: `alreadyOwned` y no se muestra como sugerencia.
4. Si hay solapamiento: requiere confirmación explícita (`confirmedOverlap`) y muestra «recibirás N mundos nuevos; ya tienes M».
5. Si comprar los mundos que faltan por separado sale más barato: `buySinglesInstead`.

Alternativas evaluadas y **no** implementadas: créditos internos (moneda virtual), reembolso parcial manual (no lo controla el desarrollador en Apple), precio dinámico (no soportado). Opción futura documentada: en Google Play, una oferta de descuento por producto, si las reglas de elegibilidad lo permiten — PENDIENTE verificar.

## 5. Proveedor de compras
`PurchaseProvider` (interfaz) con `MockPurchaseProvider` (catálogo, precios simulados, pendiente, cancelado, error, reembolso, revocación, entrega repetida, producto no disponible).

| Opción | Ventajas | Desventajas | Estado |
|---|---|---|---|
| `in_app_purchase` (Flutter oficial) | Gratis; StoreKit y Play Billing | Validación de recibos y reembolsos a cargo nuestro | Candidato Fase 3 |
| RevenueCat | Recibos, reembolsos y restauración resueltos; panel | Cuenta de terceros; datos de compra salen a un proveedor (revisar con privacidad infantil); costo por encima de su umbral gratuito (PENDIENTE verificar tarifa vigente) | Evaluar en Fase 3 con aprobación |
| Backend propio | Control total | Infraestructura y mantenimiento | Descartado en MVP |

Ninguna opción se activa sin aprobación A5.
