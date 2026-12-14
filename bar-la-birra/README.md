# Bar La Birra · lámina A-01 (anteproyecto conceptual)

Es una propuesta especulativa de interiorismo para un bar de hamburguesas y cerveza artesanal, hecha como pieza de portafolio. **El local no la encargó y no está construida.** No reproduce el logo ni la identidad gráfica del local.

## Archivos
| Archivo | Contenido |
|---|---|
| `BarLaBirra_A01.pdf` / `.svg` / `.dxf` | Versión técnica en línea: PDF vectorial y DXF en mm a escala real |
| `BarLaBirra_A01_color.pdf` / `.svg` | Versión ilustrada con texturas, vegetación y sombras |
| `*_vista_previa.png` | Vistas previas a 2× |
| `control_geometrico.txt` | Controles automáticos (107) y superficies calculadas |

## Programa
El recinto supuesto mide 10 × 18 m entre medianeros. Se ordena así, desde la calle hacia el fondo:

1. **Terraza.** Tiene un olivo en jardinera fija y un deck con toldo retráctil. Todo el mobiliario es móvil: 8 mesas plegables de 0,70 × 0,70 y 16 sillas apilables. Al cierre se guarda en la **bodega de terraza**, junto al acceso: un rack para 8 mesas y 2 pilas de 8 sillas. Después se recoge el toldo y se cierra la reja plegable del acceso.
2. **Comedor y barra.**
   - La caja está en la cabecera de la barra: allí se pide, se paga y se retira el take-away.
   - La barra tiene choperas, con una cámara de barriles bajo la contrabarra.
   - Hay una mesa comunitaria con pisos altos y 4 boxes tapizados en cuero.
   - Una ruta de 1,50 m lleva desde el acceso hasta los baños.
3. **Cocina lineal.**
   - El recorrido es: cámara › mesón refrigerado › plancha y freidoras › armado › emplatado › pasaplatos.
   - La vajilla sucia entra por una ventana de retiro, aparte del pasaplatos.
4. **Apoyo.** Cámara de frío, bodega, vestidor y WC de personal. El abastecimiento entra por la calle de servicio y el patio, y no cruza el comedor.
5. **Baños.** Un baño universal, con círculo de giro de Ø1,50 verificado, y un WC.

Son 53 puestos: 7 en la barra, 14 en la mesa comunitaria, 16 en los boxes y 16 en la terraza. La relación comedor / producción es de 61 / 39.

**Cumplimiento normativo.** La lámina no afirma cumplir la OGUC, el DS 50 ni el reglamento sanitario. Esos puntos quedan como verificaciones pendientes.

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
