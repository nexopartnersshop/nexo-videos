# Bar La Birra · lámina A-01 (anteproyecto conceptual)

Es una propuesta especulativa de interiorismo para un bar de hamburguesas y cerveza artesanal, hecha como pieza de portafolio. **El local no la encargó y no está construida.** No reproduce el logo ni la identidad gráfica del local.

## Archivos
| Archivo | Contenido |
|---|---|
| `BarLaBirra_A01.pdf` / `.svg` / `.dxf` | Versión técnica en línea: PDF vectorial y DXF en mm a escala real |
| `BarLaBirra_A01_color.pdf` / `.svg` | Versión ilustrada con texturas, vegetación y sombras |
| `*_vista_previa.png` | Vistas previas a 2× |
| `control_geometrico.txt` | Controles automáticos (174) y superficies calculadas |

## Programa (v02)
El recinto supuesto mide 10 × 24 m entre medianeros. Se ordena así, desde la calle hacia el fondo:

1. **Terraza.** Tiene un olivo en jardinera fija y un deck con toldo retráctil. Todo el mobiliario es móvil: 6 mesas plegables y 20 sillas apilables. Al cierre se guarda en la **bodega de terraza**, junto al acceso, y se cierra la reja plegable.
2. **Comedor y barra.**
   - **Barra:** mide 10 m. La caja está en la cabecera y el extremo final es la estación de garzones. Los barriles van en una cámara bajo la contrabarra.
   - **Mesas:** 12 mesas fijas de 4 personas (1,10 × 0,80) con pedestal anclado al piso, en filas cada 2,10 m.
   - **Boxes:** 7 boxes en cuero.
   - **Circulación:** una ruta de 1,50 m lleva desde el acceso hasta los baños.
3. **Cocina lineal, apoyo y patio de servicio.** El abastecimiento y los residuos no cruzan el comedor.
4. **Baños.** Un baño universal y un WC. Con este aforo hay que verificar la dotación exigida por la OGUC, que probablemente obliga a ampliarlos.

**Capacidad:** 110 puestos sentados: 14 en la barra, 48 en mesas, 28 en boxes y 20 en la terraza.

**Lámina:**
- planta a 1:100;
- corte A–A transversal a 1:50, con el mobiliario en detalle;
- corte B–B longitudinal a 1:100;
- diagrama de flujos a 1:400.

**Cumplimiento normativo:** la lámina no afirma cumplir la OGUC, el DS 50 ni el reglamento sanitario. Esos puntos quedan como verificaciones pendientes.

## Regenerar
```
cd fuente
python3 lamina.py ..                 # versión en línea + DXF
python3 lamina.py .. color           # versión ilustrada
python3 lamina.py .. --nombre "BAR SANTIAGO"   # variante de nombre
node render.js .. BarLaBirra_A01         # PDF + PNG (Playwright/Chromium)
node render.js .. BarLaBirra_A01_color
```

## Referencias consultadas
- Rachel's Burger, Neri&Hu (ArchDaily): https://www.archdaily.com/783622/rachels-burger-neri-and-hu-design-and-research-office
- Atom Burger (Archello): https://archello.com/project/atom-burger
- Street Burger (Archello): https://archello.com/project/street-burger
- Toast, planos de restaurante: https://pos.toasttab.com/blog/on-the-line/restaurant-floor-plans
- Bizfluent, relación cocina/comedor: https://bizfluent.com/restaurant-kitchen-to-dining-area-ratio.html
- WebstaurantStore, layout de comedor: https://www.webstaurantstore.com/foodservice-layout-design/
- Designing Buildings, estructura de planta de restaurante: https://designingbuildings.co.uk/wiki/Structuring_a_Restaurant_Floor_Plan

Los créditos de texturas, vegetación, tipografía y siluetas están en `CREDITOS.md`.
