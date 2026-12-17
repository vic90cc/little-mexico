---
name: validate-entitlements
description: Verifica la lógica de acceso por compra de Little México (entitlements, reembolsos, revocación, duplicados, pendientes, offline) ejecutando y, si hace falta, ampliando las pruebas de packages/little_commerce.
---
# validate-entitlements

1. `cd packages/little_commerce && dart analyze && dart test`.
2. Confirma que existen pruebas para: compra individual, paquete, pendiente (sin acceso), reembolso y revocación (pierden acceso), transacción duplicada (idempotente), producto desconocido (anomalía), producto retirado (conserva acceso), snapshot offline.
3. Si cambiaste reglas, haz una prueba de mutación manual: rompe la regla, comprueba que alguna prueba falla y restaura.
4. Registra comando, fecha y resultado en PROJECT_STATUS.md.
