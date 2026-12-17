# Siguientes acciones (exactamente 3)

1. **Fundador (≈ 45 min; A8 + A2):** hacer la búsqueda de marca y decidir el responsable y el correo de contacto del aviso. Con esos datos y la URL, Claude genera el sitio publicable.
2. **Fundador con ChatGPT:** producir el Little México Art Pack según `docs/ART_PACK_SPEC.md`. Prioridad: Milo, las 4 pantallas y los íconos de *Mi pueblito mágico* y *La cocina de la abuela*; el resto puede llegar después. Entregar el ZIP con `pack.json`.
3. **Claude, al recibir el paquete:** `python3 tools/art/assets.py import <zip>`, integrarlo, regenerar los anuncios, los videos y la lotería, pasar todas las pruebas y entregar capturas. Después, validar el copy final de Muse antes de A3.
