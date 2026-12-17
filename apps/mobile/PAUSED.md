# ⏸ Prototipo técnico PAUSADO (gate de Fase 0)

Este directorio contiene un **prototipo técnico incompleto** del juego, que empezó con el brief
anterior ("Mágico México Kids"). Se detuvo el 17-dic-2026 al adoptar el brief maestro de Little México,
cuya Fase 0 prohíbe construir el juego antes de tener una señal de pago (sección 24, DECISIONS.md D-002).

Estado real:
- **No se ha compilado** ni analizado (`flutter analyze`). **No hay pruebas ejecutadas.**
- Escritos: sistema de diseño, arte vectorial de Milo y del pueblito (código, provisional),
  motores classification/puzzle/counting (lógica + vista), Content Factory (modelos, cargador,
  validador, JSON de 3 actividades), persistencia SQLite, dificultad adaptativa, compras mock,
  lógica de parental gate, controlador, pantallas de bienvenida/perfiles/mapa.
- Faltan: pantalla de actividad, pasaporte, área parental, main.dart, pruebas, compilación.
- Nombre de paquete aún `magico_mexico_kids` (renombrar a `little_mexico` al retomar).

Modelo v2 (D-011/D-012): `lib/integrations/purchases/` todavía usa el modelo de suscripción v1. Al retomar, se reemplaza por `packages/little_commerce` (dependencia por path) y el PurchaseService. No editar aquí mientras esté en pausa.

Se retoma SOLO tras GO aprobado por el fundador. Ver NEXT_ACTIONS.md.
