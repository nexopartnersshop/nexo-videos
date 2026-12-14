# Siluetas de personas

- `siluetas_origen.png` es la lámina de siluetas reales que entregó el cliente. Antes de publicar el portafolio, conviene confirmar la licencia de esa imagen.
- `vectorizar.py` recorta tres figuras y las convierte en polígonos vectoriales escalados en mm. El resultado queda en `siluetas.json`. Las figuras son:
  - `barman`: 1,75 m;
  - `clienta_barra`: 1,65 m;
  - `cliente_camina`: 1,78 m.
- Las siluetas son vectoriales: van como relleno negro en el PDF y el SVG, y como polilíneas en el DXF (capa S-PERSONAS).
