---
name: validate-purchase-restoration
description: Comprueba la restauración de compras de Little México (reinstalación, nuevo dispositivo, compras de paquete, reembolsadas) con el proveedor simulado y documenta lo que falta validar en las tiendas sandbox.
---
# validate-purchase-restoration

1. Ejecuta las pruebas de `restore` en `packages/little_commerce/test/commerce_test.dart`.
2. Casos mínimos: tienda vacía, compra individual, paquete, compra reembolsada (no se restaura), tienda sin conexión (se mantiene el snapshot local). El progreso del niño se guarda aparte del paquete de compras y nunca se borra al restaurar.
3. El botón «Restaurar compras» debe estar en el área parental (requisito de Apple para no consumibles).
4. Lo que el simulador no cubre (Family Sharing, sandbox de Apple/Google) va a NEXT_ACTIONS como PENDIENTE con aprobación A5.
