---
name: check-budget
description: Verifica el presupuesto previsto frente al real de Little México antes de proponer cualquier gasto; actualiza business/FINOPS.md y alerta si un tramo se acerca a su techo.
---
# check-budget

1. Lee `business/FINOPS.md` §1 y `business/finops/expenses.csv` si existe.
2. Suma el gasto real por rubro, en moneda original y en MXN, con su tipo de cambio.
3. Alerta si un rubro llega al ≥ 90% de su techo o si el total supera los $5,000 MXN.
4. Todo gasto nuevo se presenta como **solicitud de aprobación**, con monto, objetivo y criterio de parada.

Nunca registres un gasto como hecho si el fundador no lo confirmó.
