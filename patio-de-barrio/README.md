# Patio de Barrio · Lámina A-01 · Anteproyecto conceptual (no construido)

| Archivo | Qué es |
|---|---|
| `PatioDeBarrio_A01.pdf` | A3 horizontal (420 × 297 mm), vectorial, sin imágenes rasterizadas. Planta y corte a 1:50. |
| `PatioDeBarrio_A01.svg` | La misma lámina en SVG editable (unidades en mm y capas por tipo de línea). Usa la tipografía Jost. |
| `PatioDeBarrio_A01.dxf` | Planta y corte A–A en escala real (1 unidad = 1 mm), con capas `A-*` (planta) y `S-*` (corte). |
| `PatioDeBarrio_A01_vista_previa.png` | Vista previa (solo para pantalla). |
| `PatioDeBarrio_A01_color.pdf` / `.svg` / `_vista_previa.png` | Versión ilustrada tipo render vectorial: materiales, texturas, sombras arrojadas y vegetación real (misma geometría y escala). |
| `prompt_render_chatgpt.md` | Prompt para generar un render en ChatGPT coherente con la planta. |
| `control_geometrico.txt` | Controles: cierre de cotas, franja libre sin invadir, corte coherente con la planta. |

**Impresión a escala:** imprime el PDF en A3 al 100 % ("Tamaño real", sin "Ajustar a página"). Para comprobarlo, mide el ancho exterior de la planta: debe dar 160 mm (8,00 m a 1:50). La escala gráfica del rótulo marca 5 m = 100 mm.

**Regenerar la lámina:** `python3 fuente/lamina.py .` y luego `node fuente/render.js .`; para la versión en color, `python3 fuente/lamina.py . color` y luego `node fuente/render.js . PatioDeBarrio_A01_color`. Requiere shapely, ezdxf y Playwright. La fuente Jost (licencia OFL) está en `fuente/fonts/`.

## Assets externos de la versión ilustrada

Todos los assets externos son de **Poly Haven** y tienen licencia **CC0**:

- **Texturas**: pavimentos, maderas, tapiz, hormigón, estuco, mulch y tierra. Están en `fuente/texturas/` y sus créditos en `fuente/texturas/CREDITOS.md`.
- **Árbol y plantas**: jacaranda y arbustos. Son modelos 3D reales renderizados en planta y en alzado, no dibujados a mano. Están en `fuente/vegetacion/` y sus créditos en `fuente/vegetacion/CREDITOS.md`.

En el PDF, las texturas y la vegetación son imágenes embebidas a su resolución nativa. Los muros, cotas, textos y mobiliario siguen siendo vectoriales.

**Personas:** son siluetas reales entregadas por el cliente, vectorizadas (`fuente/personas/`). En el corte aparecen un barman en el paso de trabajo, una clienta en la atención y un cliente recorriendo la franja libre.
