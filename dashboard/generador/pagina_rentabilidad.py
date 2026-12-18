"""Generador de la página «Rentabilidad» (PBIR) del reporte Ventas.

Borra y regenera dashboard/Ventas.Report/definition/pages/pg02Rentabilidad/ y la
agrega a pages.json después de las páginas existentes, sin cambiar la página activa.
Reutiliza los helpers, el estilo y el segmentador de Año de pagina_resumen.py.

Uso (desde la raíz del repo):
    python dashboard/generador/pagina_rentabilidad.py

Después: powerbi-report-author validate dashboard/Ventas.Report
"""
import json
import shutil

from pagina_resumen import (
    ALTO, ANCHO, MINT, NAVY, REPORTE, SCHEMA_PAGINA,
    chequear, color, columna, contenedor, escribir, lit, medida, orden_por_medida, texto, titulo,
    v_filtro_anio,
)

PAGINA = "pg02Rentabilidad"


def orden_por_columna(tabla, nombre, direccion="Ascending"):
    # Ordenar por la columna respeta su sortByColumn (Banda de descuento → None, Low, Medium, High).
    return {
        "sort": [{
            "field": {"Column": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": nombre}},
            "direction": direccion,
        }],
        "isDefaultSort": True,
    }


# ---------- visuales ----------
def v_titulo():
    return contenedor("v01Titulo", 24, 16, 800, 42, 1000, 0, {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [{
            "textRuns": [{
                "value": "Rentabilidad por producto y descuento",
                "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "20px"},
            }],
            "horizontalTextAlignment": "left",
        }]}}]},
        "visualContainerObjects": {
            "background": [{"properties": {"show": lit("false")}}],
            "border": [{"properties": {"show": lit("false")}}],
            "dropShadow": [{"properties": {"show": lit("false")}}],
            "padding": [{"properties": {k: lit("0D") for k in ("top", "bottom", "left", "right")}}],
        },
    })


def v_kpis():
    # Misma tarjeta multi-valor que «Resumen» (colores por visual: cardVisual no los hereda del tema).
    return contenedor("v02Kpis", 24, 72, 1232, 96, 1000, 1, {
        "visualType": "cardVisual",
        "query": {"queryState": {"Data": {"projections": [
            medida("Ventas", "Utilidad"),
            medida("Ventas", "Margen %"),
            medida("Ventas", "Descuentos"),
            medida("Ventas", "Unidades"),
        ]}}},
        "objects": {
            "value": [{"properties": {"fontSize": lit("20D"), "fontColor": color(MINT)}, "selector": {"id": "default"}}],
            "label": [{"properties": {"fontSize": lit("11D"), "fontColor": color(NAVY)}, "selector": {"id": "default"}}],
            "accentBar": [{"properties": {
                "show": lit("true"),
                "position": texto("Left"),
                "width": lit("4D"),
                "color": color(MINT),
            }, "selector": {"id": "default"}}],
            "padding": [{"properties": {"paddingUniform": lit("8D")}, "selector": {"id": "default"}}],
            "layout": [{"properties": {"paddingUniform": lit("0D")}, "selector": {"id": "default"}}],
        },
        "visualContainerObjects": {
            "padding": [{"properties": {k: lit("8D") for k in ("top", "bottom", "left", "right")}, "selector": {"id": "default"}}],
            "spacing": [{"properties": {"customizeSpacing": lit("true"), "verticalSpacing": lit("2D")}, "selector": {"id": "default"}}],
        },
    })


def v_margen_producto():
    # Columnas = Ventas (Mint, dataColors[0]); línea = Margen % (Navy, dataColors[1]) en eje secundario.
    return contenedor("v03MargenProducto", 24, 184, 1232, 248, 1000, 2, {
        "visualType": "lineClusteredColumnComboChart",
        "query": {
            "queryState": {
                "Category": {"projections": [columna("Ventas", "Producto")]},
                "Y": {"projections": [medida("Ventas", "Ventas")]},
                "Y2": {"projections": [medida("Ventas", "Margen %")]},
            },
            "sortDefinition": orden_por_medida("Ventas", "Ventas"),
        },
        "visualContainerObjects": titulo("Ventas y margen por producto"),
    })


def v_descuento_banda():
    # Dos series (Descuento % y Margen %): colores desde dataColors del tema, sin defaultColor
    # (en gráficos con varias series defaultColor pinta todas igual; pitfall de Microsoft).
    return contenedor("v04DescuentoBanda", 24, 448, 608, 248, 1000, 3, {
        "visualType": "clusteredColumnChart",
        "query": {
            "queryState": {
                "Category": {"projections": [columna("Ventas", "Banda de descuento")]},
                "Y": {"projections": [medida("Ventas", "Descuento %"), medida("Ventas", "Margen %")]},
            },
            "sortDefinition": orden_por_columna("Ventas", "Banda de descuento"),
        },
        "visualContainerObjects": titulo("Descuento y margen por banda de descuento"),
    })


def v_detalle_producto():
    # pivotTable (Filas + Valores): tableEx con dimensión y medidas juntas en Values puede quedar sin filas.
    return contenedor("v05DetalleProducto", 648, 448, 608, 248, 1000, 4, {
        "visualType": "pivotTable",
        "query": {
            "queryState": {
                "Rows": {"projections": [columna("Ventas", "Producto")]},
                "Values": {"projections": [
                    medida("Ventas", "Ventas"),
                    medida("Ventas", "Utilidad"),
                    medida("Ventas", "Margen %"),
                    medida("Ventas", "Unidades"),
                    medida("Ventas", "Descuentos"),
                ]},
            },
            "sortDefinition": orden_por_medida("Ventas", "Ventas"),
        },
        "objects": {
            "columnHeaders": [{"properties": {
                "columnAdjustment": texto("growToFit"),
                "autoSizeColumnWidth": lit("true"),
            }}],
            # 6 productos + encabezado + total en 248 px: texto 9 pt y 1 px de relleno por fila
            # (con el tamaño por defecto solo cabían 4 productos y aparecía scroll).
            "grid": [{"properties": {"textSize": lit("9D"), "rowPadding": lit("1D")}}],
        },
        "visualContainerObjects": titulo("Detalle por producto"),
    })


VISUALES = [v_titulo, v_kpis, v_margen_producto, v_descuento_banda, v_detalle_producto, v_filtro_anio]


def main():
    visuales = [f() for f in VISUALES]
    chequear(visuales)

    carpeta = REPORTE / "pages" / PAGINA
    if carpeta.exists():
        shutil.rmtree(carpeta)
    escribir(carpeta / "page.json", {
        "$schema": SCHEMA_PAGINA,
        "name": PAGINA,
        "displayName": "Rentabilidad",
        "displayOption": "FitToPage",
        "height": ALTO,
        "width": ANCHO,
    })
    for v in visuales:
        escribir(carpeta / "visuals" / v["name"] / "visual.json", v)

    # Agrega la página al final si no está; no toca el orden existente ni la página activa (lección 36).
    ruta_pages = REPORTE / "pages" / "pages.json"
    pages = json.loads(ruta_pages.read_text(encoding="utf-8"))
    if PAGINA not in pages.get("pageOrder", []):
        pages.setdefault("pageOrder", []).append(PAGINA)
    escribir(ruta_pages, pages)
    print(f"OK: {PAGINA} con {len(visuales)} visuales; orden {pages['pageOrder']}; activa {pages.get('activePageName')}")


if __name__ == "__main__":
    main()
