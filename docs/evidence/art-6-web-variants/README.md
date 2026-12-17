# ART-6 · Variantes web ligeras del arte — 2026-12-17

| Medición | Antes | Después |
|---|---:|---:|
| Arte descargado por la landing (Chromium, escritorio, recorrido completo) | 7534 KB | **825 KB** |
| Página completa (arte, fuentes, JS y CSS) | 8555 KB | **1846 KB** |
| Arte de carga inicial, sin `loading=lazy` (`assets.py weight`) | 1952 KB | **114 KB** |
| Carpeta `apps/landing` | 18 MB | 8 MB |

Medición en Chromium (`medicion-navegador-antes.txt`, `…-despues.txt`):
- «antes» se midió sobre el commit previo, en un worktree temporal;
- en móvil, el arte de carga inicial es casi el total porque Chromium precarga las imágenes *lazy* cercanas.

## Archivos
- `hero-escritorio.png` y `hero-movil.png`: Milo con transparencia limpia, sin el cuadro tenue que aparecía antes de corregir la receta.
- `pantallas-*.png`: las 4 pantallas de concepto en WebP.
- `comparacion-mapa-original-vs-webp.png`: recorte 1:1 del mapa; a la izquierda el PNG original (1409 KB) y a la derecha el WebP (296 KB).
- `check.txt`: `bash scripts/check.sh`, exit 0 (pytest 128, E2E 37/37, dart 35, sin hallazgos).
