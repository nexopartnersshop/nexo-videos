# Patio de Barrio · Lámina A-01 · Anteproyecto conceptual (no construido)

| Archivo | Qué es |
|---|---|
| `PatioDeBarrio_A01.pdf` | A3 horizontal (420 × 297 mm), vectorial, sin imágenes rasterizadas. Planta y corte a 1:50. |
| `PatioDeBarrio_A01.svg` | La misma lámina en SVG editable (unidades en mm y capas por tipo de línea). Usa la tipografía Jost. |
| `PatioDeBarrio_A01.dxf` | Planta y corte A–A en escala real (1 unidad = 1 mm), con capas `A-*` (planta) y `S-*` (corte). |
| `PatioDeBarrio_A01_vista_previa.png` | Vista previa (solo para pantalla). |
| `control_geometrico.txt` | Controles: cierre de cotas, franja libre sin invadir, corte coherente con la planta. |

**Impresión a escala:** imprime el PDF en A3 al 100 % ("Tamaño real", sin "Ajustar a página"). Para comprobarlo, mide el ancho exterior de la planta: debe dar 160 mm (8,00 m a 1:50). La escala gráfica del rótulo marca 5 m = 100 mm.

**Regenerar la lámina:** `python3 fuente/lamina.py .` y luego `node fuente/render.js .`. Requiere shapely, ezdxf y Playwright. La fuente Jost (licencia OFL) está en `fuente/fonts/`.
