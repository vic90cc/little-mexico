# Little México Art Pack: especificación técnica de entrega

**Estado (2026-12-17, D-022):**
- La dirección artística y el arte definitivo se hacen **fuera de este repositorio, con ChatGPT**.
- Todo el arte actual de `content/art/` es **placeholder temporal**; no se sigue rediseñando.
- Este documento define qué debe traer el paquete para integrarlo **sin tocar la lógica de negocio**.

La fuente de verdad es `content/art/asset_manifest.json`. Para ver la tabla vigente de slots, ejecuta `python3 tools/art/assets.py report`.

## 1. Estructura del paquete

Puede ser una carpeta o un `.zip`, con o sin carpeta raíz:

```
Little_Mexico_Art_Pack/
  pack.json                       # obligatorio: procedencia y derechos
  character.milo.main.png         # un archivo por slot: <asset_id>.<png|svg>
  vocab.sol.png
  world.mexican_kitchen.icon.png
  screen.map.png
  ...
  NOTAS.md                        # opcional; los .md y .txt se ignoran
```

- **Nombre del archivo:** exactamente el `asset_id` más la extensión `.png` o `.svg`. Un nombre que no esté en el manifiesto rechaza el paquete completo.
- **Entregas parciales:** se aceptan. Los slots que no vengan siguen con su placeholder; el importador los lista.
- **`pack.json`:**

```json
{
  "pack_version": "1.0",
  "created": "2026-12-20",
  "tool": "ChatGPT (generación de imágenes) + edición del fundador",
  "rights_note": "Arte generado para Little México; el fundador confirma que puede usarlo comercialmente y que no imita personajes ni marcas de terceros."
}
```

## 2. Reglas comunes

| Regla | Detalle |
|---|---|
| Formatos | **PNG** (recomendado con ChatGPT) o **SVG**. No se aceptan JPG, WebP, GIF ni PSD. |
| Color | sRGB, 8 bits por canal. |
| Fondo | **Transparente** (canal alfa) en personajes, vocabulario e íconos de mundo. Las pantallas y el ícono de la app van **opacos**. |
| Proporción | Exacta, con ±2 % de tolerancia. El importador mide cada PNG. |
| Tamaño mínimo | Ancho mínimo por slot (ver §3). Se recomienda entregar el tamaño indicado. |
| Peso máximo | Por slot (ver §3). Comprime los PNG, por ejemplo con TinyPNG u `oxipng`, sin perder transparencia. |
| Encuadre | Personaje o objeto centrado, con un margen de ~8 % alrededor. Sin texto dentro de la imagen, salvo el logotipo. |
| SVG | Debe tener `viewBox`. Sin `<script>`, eventos `on*`, `<foreignObject>`, fuentes ni imágenes externas. Los textos van convertidos a trazos. |
| Metadatos | Los bloques de texto y EXIF del PNG se eliminan al integrar. |
| Seguridad infantil | Sin niños reales ni identificables. Sin marcas, personajes ni estilos reconocibles de terceros. Sin estereotipos (sombrero de charro o sarape como chiste). |

### Notas para ChatGPT
ChatGPT entrega 1024×1024, 1536×1024 o 1024×1536.
- **Cuadrados (1:1):** úsalos tal cual (1024×1024).
- **Pantallas (16:9):** genera en 1536×1024 y **recorta a 1536×864**, o escala a 1600×900. El importador rechaza un 3:2 sin recortar.
- **Logotipo (4:1):** recorta un horizontal a 1600×400.
- **Transparencia:** pídela explícitamente («fondo transparente, PNG») y revisa que el fondo no venga blanco. El importador rechaza un PNG sin canal alfa donde se requiere transparencia.
- **Consistencia de Milo:** usa la misma imagen de referencia de Milo en cada conversación, para mantener el poncho turquesa con rombo naranja y amarillo, las branquias coral (3 por lado), los ojos cafés, la cola moteada y las proporciones del diseño aprobado (Art Pack 1.0).

## 3. Slots

### Requeridos (35): hoy son placeholders y la landing, los anuncios, los videos y la lotería los usan

| Grupo | asset_id | Formato | Proporción | Recomendado | Mínimo | Máx. | Fondo | Lo usan |
|---|---|---|---|---|---|---|---|---|
| Personaje | `character.milo.main` | png/svg | 1:1 | 1024×1024 | 900 px | 1200 KB | transparente | landing (encabezado y portada), anuncios, videos, lotería |
| Marca | `brand.favicon` | png/svg | 1:1 | 512×512 | 512 px | 200 KB | transparente | ícono del sitio (legible a 32 px: solo la cara de Milo) |
| Pantallas | `screen.map`, `screen.color_houses`, `screen.build_house`, `screen.count_pots` | png/svg | 16:9 | 1600×900 | 1280 px | 1500 KB | opaco | landing («así se ve»), anuncios, videos |
| Vocabulario (16) | `vocab.sol`, `vocab.luna`, `vocab.estrella`, `vocab.corazon`, `vocab.casa`, `vocab.flor`, `vocab.nopal`, `vocab.piramide`, `vocab.maceta`, `vocab.ajolote`, `vocab.aguacate`, `vocab.tortuga`, `vocab.mariposa`, `vocab.pez`, `vocab.pinata`, `vocab.taco` | png/svg | 1:1 | 1024×1024 | 512 px | 400 KB | transparente | lotería, landing, anuncios y videos |
| Mundos (13) | `world.<world_id>.icon` para los 13 mundos de `catalog.json`: magical_village, mexican_kitchen, first_spanish_words, grandparents_games, xochimilco, day_of_the_dead, magical_posadas, little_artisans, maya_jungle, monarch_forest, mexico_sings_dances, little_market, enchanted_caribbean | png/svg | 1:1 | 1024×1024 | 512 px | 400 KB | transparente | tarjetas de mundos de la landing (64 px) y de la tienda parental, anuncios |

Las pantallas son **imágenes de concepto** del juego, no capturas reales. La landing y los anuncios siguen diciendo «concepto · en desarrollo».

### Opcionales (10): se reservan para después y nada los usa todavía

| asset_id | Formato | Proporción | Recomendado | Mínimo | Fondo | Uso futuro |
|---|---|---|---|---|---|---|
| `brand.logo.horizontal` | png/svg | 4:1 | 1600×400 | 1200 px | transparente | landing y anuncios |
| `brand.app_icon` | png | 1:1 | 1024×1024 | 1024 px | **opaco, sin texto** | App Store y Google Play |
| `character.milo.celebrate`, `.think`, `.point` | png/svg | 1:1 | 1024×1024 | 900 px | transparente | juego y anuncios |
| `character.balam.main`, `character.quetzali.main`, `character.moni.main`, `character.xolo.main`, `character.tita.main` | png/svg | 1:1 | 1024×1024 | 900 px | transparente | juego |

Para añadir un slot nuevo, agrega una entrada al manifiesto con su `spec` y sus consumidores. Es un cambio de código, no del Art Pack.

## 4. Integración (Claude Code o el fundador)

```bash
python3 tools/art/assets.py import ~/Downloads/Little_Mexico_Art_Pack.zip          # 1) solo valida
python3 tools/art/assets.py import ~/Downloads/Little_Mexico_Art_Pack.zip --apply  # 2) integra
python3 tools/landing/build_catalog_js.py
python3 tools/lead_magnet/build_loteria.py && node tools/lead_magnet/print_pdf.js && bash tools/art/sync_landing_assets.sh
node tools/art/build_ad_stills.js && node tools/video/render.js
bash scripts/check.sh                                                              # 3) todo en verde
```

Qué hace `--apply`:
- copia cada archivo a `content/art/final/<grupo>/<asset_id>.<ext>` y elimina los metadatos de los PNG;
- marca el slot como `final`, guarda `placeholder_file` y registra el paquete en `art_packs`;
- regenera `content/art/asset_paths.js`, reescribe `src` y el alto proporcional de las imágenes de `index.html`, y genera las **variantes web ligeras** de la landing (WebP; ver docs/ARCHITECTURE.md, ART-6). Los originales no se publican en la landing.

Por eso conviene entregar los PNG en la resolución recomendada: el peso del original no afecta a la landing, solo a los anuncios, los videos y la lotería impresa.

Qué **no** cambia:
- `catalog.json`, precios, productos, compras, textos ni pruebas de negocio;
- los placeholders, que se conservan en `content/art/` (para revertir, se restaura el manifiesto con git).

Después de integrar, falta lo que el importador no puede verificar:
- revisión visual del fundador;
- revisión cultural (A6);
- contraste y legibilidad a 64 px;
- que no se parezca a terceros.

## 5. Fuera del alcance de este paquete
- Tipografías: Baloo 2 y Nunito, con licencia SIL OFL, ya incluidas.
- Videos e imágenes de anuncios: se **regeneran** desde el arte nuevo con los generadores del repo.
- Audio y voz.
- Arte del juego Flutter (en pausa): usará este mismo manifiesto cuando se reanude.
