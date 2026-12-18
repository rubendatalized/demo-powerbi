# Demo rápida: ventas y rentabilidad (Financial Sample)

Documento único de la demo. Claude Code anota aquí lo que construye.

## Fuente de datos

- **Dataset:** Financial Sample de Microsoft (`datos/Financial Sample.xlsx`), tabla `financials`: 700 filas, 16 columnas, años 2013–2014, productos ficticios.
- **Fuente:** https://learn.microsoft.com/power-bi/create-reports/sample-financial-download
- **Columnas:** Segment, Country, Product, Discount Band, Units Sold, Manufacturing Price, Sale Price, Gross Sales, Discounts, " Sales" (con un espacio al inicio), COGS, Profit, Date, Month Number, Month Name, Year.

## Decisiones

- **Modo demo rápida:** se saltan requerimientos, exploración y prototipo (fases 1–3 del flujo SkillsPowerBi), autorizado por el usuario. El flujo completo se ve en el taller de Olist.
- **Alcance:** una página «Resumen» de 1280×720 y luego iteraciones cortas. Iteración 9: segunda página «Rentabilidad» (producto y banda de descuento), aprobada por el usuario el 18-dic-2026.
- **Idioma:** español en el modelo y el reporte.
- **Proyecto:** `dashboard/Ventas.pbip`, Import desde el Excel con un parámetro de Power Query «Carpeta del repo» (cada persona clona el repo en otra carpeta).
- **Publicación:** fuera de alcance.

## Modelo

Construido en vivo en Desktop con el Power BI Authoring MCP Server (sin editar TMDL a mano). Import, cultura es-CL.

- **Parámetro `Carpeta del repo`** (texto, sin barra final): ruta local del repo. Para otra PC: Transformar datos > Editar parámetros.
- **`Ventas`** (hecho, 700 filas, grano segmento × país × producto × banda de descuento × mes): lee `#"Carpeta del repo" & "\datos\Financial Sample.xlsx"`, tabla `financials`.
  - Visibles: Segmento, País (categoría Country), Producto, Banda de descuento (ordenada por `Orden banda de descuento`: None, Low, Medium, High).
  - Ocultas (las usan las medidas o la relación): Fecha, Unidades vendidas, Importe ventas (`" Sales"`), Importe descuentos, Importe utilidad. Tipo Decimal.
  - Oculta, de orden: `Orden banda de descuento` (Int64, paso `OrdenBanda` de Power Query: 1 None, 2 Low, 3 Medium, 4 High).
  - Se descartaron de la fuente: precios unitarios, Gross Sales, COGS y Month Number/Month Name/Year (los cubre `Fecha`).
- **`Fecha`** (Power Query, años completos según min/max de `Ventas[Fecha]`, marcada como tabla de fechas): Fecha, Año, Trimestre, Mes (orden por Número de mes), Mes año (orden por Año mes número), Inicio de mes.
- **Relación:** `Ventas[Fecha]` * → 1 `Fecha[Fecha]`, una dirección.
- **Medidas** (tabla `Ventas`, carpeta `01 Ventas`, con descripción):

  | Medida | DAX | Formato |
  |---|---|---|
  | Ventas | `SUM ( Ventas[Importe ventas] )` | `$#,##0` |
  | Utilidad | `SUM ( Ventas[Importe utilidad] )` | `$#,##0` |
  | Margen % | `DIVIDE ( [Utilidad], [Ventas] )` | `0.0%` |
  | Unidades | `SUM ( Ventas[Unidades vendidas] )` | `#,##0` |
  | Descuentos | `SUM ( Ventas[Importe descuentos] )` | `$#,##0` |
  | Descuento % | `DIVIDE ( [Descuentos], [Ventas] + [Descuentos] )` (sobre ventas brutas, definición elegida por el usuario) | `0.0%` |

- **Validación (DAX agregado por año):** 2013 → Ventas 26,4 M, Utilidad 3,9 M, Margen 14,7 %; 2014 → Ventas 92,3 M, Utilidad 13,0 M, Margen 14,1 %. Total 118,7 M = total del Excel. `INFO.MEASURES()` sin errores. Los datos de 2013 parten en septiembre.
- **Validación de Descuento %** (18-dic-2026): igual a `Discounts / Gross Sales` de `financials` en las 11 combinaciones año × banda (diferencia ≤ 3e-17). Total 7,2 %; por banda en 2014: None 0 %, Low 2,6 %, Medium 7,4 %, High 12,3 %. Ventas, Utilidad y Margen % sin cambios respecto de la línea base.
- **Modelo:** `discourageImplicitMeasures = true`; fecha automática desactivada (`__PBI_TimeIntelligenceEnabled = 0`). El 18-dic-2026 se eliminaron sus restos ocultos (`LocalDateTable_b359…` de `financials[Date]` y `DateTableTemplate_0a95…`), tras comprobar que ningún visual ni medida los usaba. La única tabla de fechas es `Fecha`.
- **Tabla `financials` (decisión del usuario, 18-dic-2026): se conserva.** Es la importación original de la fuente y se usará en el futuro. Hoy no la usa ningún visual ni medida; sirvió de referencia independiente para validar `Descuento %` (`Discounts / Gross Sales`). No borrarla ni proponerla como limpieza.

## Visuales

Página `pg01Resumen` («Resumen», 1280×720), generada por `dashboard/generador/pagina_resumen.py` (borra y regenera la página; volver a correrlo tras cada cambio). Validada con `powerbi-report-author validate` y revisada con captura en Desktop.

| Visual | Tipo | Posición (x, y, ancho × alto) | Campos |
|---|---|---|---|
| v01Titulo | textbox | 24, 16, 800 × 42 | «Ventas y rentabilidad · Financial Sample 2013–2014» |
| v02Kpis | cardVisual multi-valor | 24, 72, 1232 × 96 | Ventas, Utilidad, Margen % |
| v03TendenciaVentas | lineChart | 24, 184, 1232 × 248 | Eje: Fecha[Inicio de mes] · Valor: Ventas |
| v04VentasPais | clusteredBarChart (barras horizontales) | 24, 448, 608 × 248 | Eje: Ventas[País] · Valor: Ventas (orden descendente: mayor arriba) |
| v05VentasSegmento | clusteredBarChart (barras horizontales) | 648, 448, 608 × 248 | Eje: Ventas[Segmento] · Valor: Ventas (orden descendente: mayor arriba) |
| v06FiltroAnio | slicer (desplegable) | 1000, 8, 256 × 56 | Fecha[Año] · filtra toda la página; sin selección = todos los años · sincronizado con «Rentabilidad» (`syncGroup` `FiltroAnio`) |

Página `pg02Rentabilidad` («Rentabilidad», 1280×720), generada por `dashboard/generador/pagina_rentabilidad.py` (borra y regenera solo esa página; reutiliza los helpers y el segmentador de `pagina_resumen.py`). Pregunta que responde: qué productos dejan margen y cuánto margen se lleva el descuento. Solo visuales nativos.

| Visual | Tipo | Posición (x, y, ancho × alto) | Campos |
|---|---|---|---|
| v01Titulo | textbox | 24, 16, 800 × 42 | «Rentabilidad por producto y descuento» |
| v02Kpis | cardVisual multi-valor | 24, 72, 1232 × 96 | Utilidad, Margen %, Descuentos, Unidades |
| v03MargenProducto | lineClusteredColumnComboChart | 24, 184, 1232 × 248 | Eje: Ventas[Producto] · Columnas: Ventas · Línea: Margen % (orden descendente por Ventas) |
| v04DescuentoBanda | clusteredColumnChart | 24, 448, 608 × 248 | Eje: Ventas[Banda de descuento] (None → High) · Valores: Descuento %, Margen % |
| v05DetalleProducto | pivotTable | 648, 448, 608 × 248 | Filas: Ventas[Producto] · Valores: Ventas, Utilidad, Margen %, Unidades, Descuentos (columnas ajustadas al ancho) |
| v06FiltroAnio | slicer (desplegable) | 1000, 8, 256 × 56 | Fecha[Año] · mismo `syncGroup` `FiltroAnio` que «Resumen» |

**Tema:** `Datalized-<guid>.json` en `StaticResources/RegisteredResources/`, generado y registrado en `report.json` por `dashboard/generador/tema_datalized.py` (rota el sufijo en cada ejecución para que Desktop no use la versión en caché). Esquema `reportThemeSchema-2.160`.

Colores oficiales de Datalized:

| Color | Hex | Uso |
|---|---|---|
| Mint | #5DC0A0 | Primera serie (barras y línea), cifras de KPIs, acentos |
| Navy | #0D0F3C | Títulos, textos, segunda serie |
| Mint oscuro | #2A7A64 | Series adicionales, resaltados (`good`, máximo de gradiente) |

- `dataColors`: Mint, Navy, Mint oscuro, y tintes con `theme shade-color` (#AEE0D0, #6E6F8A, #DFF2EC, #DBDBE2).
- `firstLevelElements` y `textClasses` en Navy; ejes y leyendas (`secondLevelElements`) en Navy aclarado #6E6F8A para mantener jerarquía; `tableAccent` = Mint.
- Las cifras, las etiquetas y la barra de acento de la tarjeta (`v02Kpis`) se colorean en el generador de la página, porque `cardVisual` no las hereda del tema: cifras Mint, etiquetas Navy, barra de acento Mint a la izquierda.
- Contraste: Mint sobre blanco da ~2,2:1, bajo el 3:1 que pide WCAG para texto grande. Si el reporte debe ser accesible, usar Mint oscuro (#2A7A64) para las cifras y dejar Mint en barras y acentos.

El generador de «Resumen» elimina las páginas sin visuales (así se quitó la «Página 1» vacía que creó Desktop, a pedido del usuario) y conserva las demás páginas en `pageOrder`, como «Rentabilidad».

## Iteraciones

_Lo completa Claude Code: un registro corto por cada pedido._

1. **Revisión de la primera captura:** se apagó el valor central de la dona de segmentos (se cortaba en «$119 …» y repetía la tarjeta de Ventas).
2. **Eliminar la página vacía:** el generador ahora borra las páginas sin visuales; se quitó «Página 1». Validado, recargado y revisado con captura.
3. **Ventas por país a barras horizontales:** `v04VentasPais` pasó de columnas a `clusteredBarChart`, ordenado de mayor a menor por Ventas (Estados Unidos arriba, México abajo). Solo cambia el tipo de visual; el modelo no se tocó.
4. **Ventas por segmento de anillo a barras horizontales:** con 5 categorías se comparan mejor por largo que por ángulo. `v05VentasSegmento` pasó a `clusteredBarChart` ordenado de mayor a menor (Government, Small Business, Enterprise, Midmarket, Channel Partners); se quitó el ajuste `centerValue`, propio de la dona.
5. **Tema Datalized** (morado #260C4C, menta #11C99C, verde #32CB9F): tema custom registrado en el reporte; línea, barras y títulos pasan a morado. Las tarjetas siguen con valores en negro (el tema no llega a ese formato de `cardVisual`).
6. **Colores oficiales de Datalized** (reemplaza la iteración 5): Mint #5DC0A0 para la primera serie, KPIs y acentos; Navy #0D0F3C para títulos, textos y segunda serie; Mint oscuro #2A7A64 para series adicionales y resaltados. Mismo tema `Datalized` con sufijo nuevo. Barras y línea en Mint; tarjetas con cifras Mint, etiquetas Navy y barra de acento Mint (configuradas en el visual).
7. **Volver a la versión de la iteración 6:** el usuario cambió el reporte en Desktop y no le gustó el resultado. Al comparar los archivos con los generadores aparecieron dos diferencias: «Ventas por segmento» había vuelto a ser anillo y la primera serie del tema había pasado a rojo #D32F2F. Se corrieron de nuevo los dos generadores (tema con un sufijo nuevo, `Datalized-16da738f.json`), se validó sin errores y la captura coincide con la iteración 6.
8. **Segmentador de Año:** `v06FiltroAnio` arriba a la derecha, a la altura del título y alineado con el borde derecho de las tarjetas. Filtra los cinco visuales de la página; «Todas» por defecto y permite elegir varios años. Primero se probó en mosaicos horizontales, pero en 56 px de alto se veía como lista vertical con scroll, así que quedó como desplegable. Validado, recargado y revisado con captura.
9. **Segunda página «Rentabilidad»** (18-dic-2026, prueba final de las skills actualizadas a powerbi-authoring 0.3.26):
   - **Modelo** (MCP en vivo, workflow `modify-model`): columna oculta `Orden banda de descuento` (Power Query) y `Banda de descuento` ordenada None → High; medida `Descuento %` sobre ventas brutas; se eliminaron los restos de la fecha automática. Validado contra `financials` y con regresión sin cambios.
   - **Reporte** (`pagina_rentabilidad.py`, modo authoring): 6 visuales nativos; segmentador de Año sincronizado con «Resumen» (`syncGroup` `FiltroAnio`).
   - **Revisión con captura:** en la primera captura la tabla mostraba 4 de 6 productos con scroll; se bajó a texto 9 pt con 1 px de relleno por fila (`grid.textSize`, `grid.rowPadding`) y ahora caben los 6 productos y el total. `validate` sin errores (avisos conocidos: alto del segmentador y esquema de `report.json` no descargable).
