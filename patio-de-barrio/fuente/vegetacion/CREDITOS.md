# Créditos de vegetación

El árbol y las plantas **no están dibujados a mano**. Son modelos 3D reales de **Poly Haven** (https://polyhaven.com/models), con licencia **CC0** (dominio público). Se renderizaron en vista ortogonal superior (planta) y lateral (corte), con fondo transparente y luz de sol desde arriba a la izquierda, la misma que usan las sombras de la lámina.

| Archivos | Modelo de origen (Poly Haven) |
|---|---|
| jacaranda_planta.png, jacaranda_alzado.png | jacaranda_tree |
| shrub_01_*.png | shrub_01 |
| shrub_02_*.png | shrub_02 |
| shrub_03_*.png | shrub_03 |
| fern_02_*.png | fern_02 |

- `*_sombra.png`: la silueta (alfa) de cada render, desenfocada. Se usa como sombra arrojada sobre el pavimento.
- Proceso:
  1. `render3d.js` y `render3d.html` (three.js 0.160, Chromium sin interfaz) renderizan el glTF de 1k: `node render3d.js <modelo> top|side <salida.png> <px>`. Necesita un servidor estático local en la carpeta que contiene `models/` y `node_modules/three`.
  2. Cada variante se recorta y se ilumina levemente.
- Fuentes descartadas: Wikimedia Commons se intentó primero, pero rechaza descargas automáticas sin un contacto en el User-Agent.
