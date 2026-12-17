# Regla permanente: monetización (modelo v2, DECISIONS D-011)

- Modelo: un mundo gratuito + mundos individuales y paquetes de **pago único** (no consumibles). La suscripción no es parte del MVP; solo se mide interés (EXP-E) y nunca se cobra.
- Fuente única de precios, productos y paquetes: `business/catalog/catalog.json`. Los precios son hipótesis; el precio real lo muestra la tienda.
- `product_id` siempre distinto de `world_id`. Un producto individual = 1 mundo; un paquete ≥ 2 mundos. El acceso se resuelve con `packages/little_commerce` (entitlements por mundo), nunca con lógica por producto.
- Un paquete solo se vende cuando **todos** sus mundos están publicados. Ningún producto promete mundos futuros.
- Compras solo desde el área parental, tras la puerta parental. El área infantil no muestra precios, candados con precio, banners ni recordatorios de compra.
- Prohibido: publicidad, monedas virtuales, loot boxes, consumibles de presión, temporizadores o urgencia comercial, descuentos falsos.
- Paquetes con mundos ya adquiridos: mostrar qué es nuevo y qué ya se tiene, pedir confirmación explícita y recomendar comprar individuales si sale más barato. No se usan créditos ni precios dinámicos por propiedad previa (no soportados por Apple; ver docs/MONETIZATION.md).
- Lo comprado no caduca, se puede restaurar y funciona offline; el progreso del niño nunca depende de una compra.
- Compras reales, cuentas de tienda o RevenueCat: requieren aprobación del fundador (A5).
