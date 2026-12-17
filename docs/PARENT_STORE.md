# Tienda parental «Little México — Nuevas aventuras» (diseño)

**Estado:** diseño + lógica simulada (`purchase_advisor.dart`, `purchase_service.dart`) + **prototipo HTML navegable** en `apps/parent-store-prototype/index.html` (lee el catálogo real; compras y restauración simuladas en memoria; 5 pruebas E2E). Sin UI Flutter todavía (la app está pausada hasta el GO). El prototipo replica las reglas del asesor en JS: si cambian en Dart, hay que actualizar `store.js`.

## Acceso
Área parental → puerta parental (operación aritmética o mantener pulsado, sin texto para el niño) → «Nuevas aventuras». La autorización caduca a los 5 minutos y cada compra la exige. El área infantil nunca muestra precios, candados con precio ni banners: un mundo no adquirido aparece como «Muy pronto con tu familia» sin llamada a comprar.

## Pantalla
```
┌ Little México — Nuevas aventuras ─────────────── [Restaurar compras] ┐
│ Tus mundos: Mi pueblito mágico ✓ · La cocina de la abuela ✓          │
│                                                                      │
│ [Mundo] Mis primeras palabras    Disponible     US$4.99  [Ver]       │
│ [Mundo] Juegos de mis abuelitos  Próximamente                         │
│ [Paquete] Primeras aventuras     Recibirás 2 mundos nuevos           │
│           Ya tienes: La cocina de la abuela  US$12.99 [Ver detalle]  │
│           «Comprar los 2 mundos por separado cuesta US$9.98»         │
└──────────────────────────────────────────────────────────────────────┘
```
Etiquetas: **Disponible**, **Adquirido**, **Incluido en este paquete**, **Próximamente**. Precios: los localizados de la tienda.

## Detalle y confirmación
- Lista de mundos con estado (nuevo / ya lo tienes).
- Con solapamiento: casilla obligatoria «Entiendo que ya tengo N de estos mundos» antes del botón de la tienda.
- Sin contadores, «solo hoy», precios tachados falsos ni mensajes dirigidos al niño.

## Estados tras comprar
Éxito → «Listo: <mundo> ya está en el mapa». Pendiente (p. ej. «Pedir a la familia») → «Esperando aprobación; no se ha cobrado». Cancelado / error → sin cambios, sin insistir. Reembolso o revocación → el mundo desaparece del mapa; el progreso y las estampas ganadas se conservan.
