# Priorización de mundos (GENERADO — no editar a mano)

Generado por `python3 business/prioritization/prioritize.py --write` a partir de `weights.json` y `world_scores.csv`.

> **HIPÓTESIS.** Todavía no hay demanda observada (columna en 0 para todos). El ranking cambiará cuando lleguen selecciones de mundos de la landing, reservas o ventas reales. Cambiar el roadmap requiere aprobación del fundador.

Pesos: willingness_to_pay 25%, observed_demand 20%, differentiation 15%, addon_potential 15%, engine_reuse 10%, dev_cost_inverse 10%, seasonality 5%. Puntaje = suma ponderada (0–5) convertida a 0–100.

| # | Mundo | Puntaje | Pago | Demanda | Difer. | Compras adic. | Reuso | Costo⁻¹ | Temporada | Evidencia |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | La cocina de la abuela | 65.0 | 4 | 0 | 4 | 4 | 5 | 4 | 3 | HIPÓTESIS: tema cotidiano y familiar; reutiliza clasificación/conteo/secuencias del pueblito |
| 2 | Día de Muertos | 60.0 | 4 | 0 | 4 | 3 | 4 | 3 | 5 | HIPÓTESIS: fuerte estacionalidad oct-nov; requiere revisión cultural cuidadosa |
| 3 | Mis primeras palabras en español | 60.0 | 4 | 0 | 3 | 5 | 4 | 3 | 2 | HIPÓTESIS: atiende el motivo 'practicar español'; requiere mucho audio |
| 4 | Mi pequeño mercadito | 55.0 | 3 | 0 | 3 | 4 | 5 | 4 | 1 | HIPÓTESIS: reutiliza conteo y clasificación; complementa cocina y palabras |
| 5 | Posadas mágicas | 55.0 | 3 | 0 | 4 | 3 | 4 | 3 | 5 | HIPÓTESIS: estacional diciembre |
| 6 | Juegos de mis abuelitos | 53.0 | 3 | 0 | 5 | 3 | 3 | 3 | 2 | HIPÓTESIS: muy diferenciador (lotería |
| 7 | El bosque de las monarcas | 50.0 | 3 | 0 | 3 | 3 | 4 | 3 | 3 | HIPÓTESIS: estacional nov-mar; ciencias naturales |
| 8 | Aventura en Xochimilco | 50.0 | 3 | 0 | 4 | 3 | 3 | 3 | 2 | HIPÓTESIS: conecta con Milo; mecánicas de navegación nuevas |
| 9 | Taller de pequeños artesanos | 49.0 | 3 | 0 | 4 | 3 | 3 | 3 | 1 | HIPÓTESIS: creatividad; motor de colorear nuevo |
| 10 | Secretos de la selva maya | 47.0 | 3 | 0 | 4 | 3 | 3 | 2 | 1 | HIPÓTESIS: arte de escenario complejo |
| 11 | México canta y baila | 46.0 | 3 | 0 | 4 | 3 | 2 | 2 | 2 | HIPÓTESIS: música original costosa de producir |
| 12 | El Caribe encantado | 44.0 | 3 | 0 | 3 | 2 | 3 | 3 | 2 | HIPÓTESIS: tema turístico menos distintivo |
