# Corrida: arquitectura de recursos para el Art Pack (2026-12-17, D-022)

`bash scripts/check.sh`, con exit 0:
- `assets.py check`: OK;
- pytest **122 passed** (+20 de `test_assets.py`: manifiesto, sincronía de derivados, cero rutas de arte fijas en el código, 10 rechazos del importador, procedencia, ZIP inseguro, integración completa con un Art Pack SINTÉTICO en una copia temporal, especificación = manifiesto);
- E2E **33/33**;
- dart **35 passed**.

Además se verificó a mano que el resultado visual no cambió:
- las imágenes de anuncios regeneradas son idénticas píxel por píxel (`S-nofee-en`, diferencia nula);
- el video `A2-roots-en` regenerado es idéntico en 4 cuadros (diferencia máxima 0);
- la lotería carga fuentes e imágenes con rutas relativas.

CLI: un ZIP sintético con un 1536×1024 en `screen.map` fue rechazado («se espera 16:9») sin cambiar nada.
