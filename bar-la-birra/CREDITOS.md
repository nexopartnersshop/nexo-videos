# Créditos · Bar La Birra

## Texturas (`fuente/texturas/`)
Todas provienen de **Poly Haven** (https://polyhaven.com) y tienen licencia **CC0** (dominio público). Para la lámina se recolorearon a la paleta rojo vino, ámbar y negro, y se redujeron a 512 px.

| Archivo | Textura de origen (Poly Haven) |
|---|---|
| hormigon_pulido.jpg | smooth_concrete_floor |
| ladrillo.jpg | brick_wall_001 |
| cuero_ambar.jpg, cuero_vino.jpg | brown_leather (teñido) |
| terrazzo.jpg | terrazzo_tiles |
| contrachapado.jpg | plywood |
| deck.jpg | wood_floor_deck |
| grava.jpg | gravel_floor |
| acero_negro.jpg | metal_plate |
| baldosa_cocina.jpg | anti_skid_tiles |
| piedrecilla.jpg | pebbles |
| madera_oscura.jpg | dark_wooden_planks |
| caucho.jpg | rubber_tiles |

## Vegetación (`fuente/vegetacion/`)
Son modelos 3D de **Poly Haven** (CC0), renderizados en vista ortogonal (planta y alzado) con three.js. Cada uno tiene su sombra en un PNG aparte.

| Archivo | Modelo de origen |
|---|---|
| olivo_* | island_tree_01 |
| arbol_carcaj_* | quiver_tree_01 |
| maceta_geranio_* | potted_plant_01 |
| maceta_singonio_* | potted_plant_02 |
| maceta_suculenta_* | potted_plant_04 |
| suculenta_0…8 | cheiridopsis_succulent (separada en matas) |

## Tipografía (`fuente/fonts/`)
Barlow y Barlow Condensed, de Jeremy Tribby. Licencia **SIL Open Font License 1.1** (ver `fuente/fonts/OFL.txt`). Están incrustadas en el PDF.

## Personas (`fuente/personas/`)
- `siluetas_origen.png` es la lámina de siluetas que entregó el cliente. Antes de publicar el portafolio, hay que confirmar su licencia.
- `vectorizar.py` recorta cuatro figuras y las escala a su altura real:
  - barman: 1,75 m;
  - clienta en barra: 1,65 m;
  - amigas: 1,68 m;
  - cliente: 1,78 m.
- Las figuras quedan como polígonos en `siluetas.json`.
