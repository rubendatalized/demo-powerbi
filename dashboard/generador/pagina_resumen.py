"""Generador de la página «Resumen» (PBIR) del reporte Ventas.

Borra y regenera dashboard/Ventas.Report/definition/pages/pg01Resumen/ y agrega
la página a pages.json sin tocar el orden de las páginas existentes.

Uso (desde la raíz del repo):
    python dashboard/generador/pagina_resumen.py

Después: powerbi-report-author validate dashboard/Ventas.Report
"""
import json
import shutil
from pathlib import Path

REPORTE = Path(__file__).resolve().parents[1] / "Ventas.Report" / "definition"
PAGINA = "pg01Resumen"
ANCHO, ALTO = 1280, 720
SCHEMA_PAGINA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
SCHEMA_VISUAL = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json"

# Colores oficiales de Datalized (los mismos de tema_datalized.py).
MINT, NAVY = "#5DC0A0", "#0D0F3C"


# ---------- helpers de expresiones ----------
def lit(valor):
    return {"expr": {"Literal": {"Value": valor}}}


def texto(s):
    return lit("'" + s.replace("'", "''") + "'")


def color(hex_):
    return {"solid": {"color": texto(hex_)}}


def medida(tabla, nombre):
    return {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": nombre}},
        "queryRef": f"{tabla}.{nombre}",
        "nativeQueryRef": nombre,
    }


def columna(tabla, nombre):
    return {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": nombre}},
        "queryRef": f"{tabla}.{nombre}",
        "nativeQueryRef": nombre,
        "active": True,
    }


def orden_por_medida(tabla, nombre, direccion="Descending"):
    return {
        "sort": [{
            "field": {"Measure": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": nombre}},
            "direction": direccion,
        }],
        "isDefaultSort": True,
    }


def titulo(texto_titulo):
    return {
        "title": [{"properties": {"show": lit("true"), "text": texto(texto_titulo)}}],
        "subTitle": [{"properties": {"show": lit("false")}}],
    }


def contenedor(nombre, x, y, w, h, z, tab, visual):
    return {
        "$schema": SCHEMA_VISUAL,
        "name": nombre,
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": visual,
    }


# ---------- visuales ----------
def v_titulo():
    return contenedor("v01Titulo", 24, 16, 800, 42, 1000, 0, {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [{
            "textRuns": [{
                "value": "Ventas y rentabilidad · Financial Sample 2013–2014",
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
    # Tarjeta multi-valor (guía cardVisual de Microsoft). Lienzo 720: valor 20 pt, etiqueta 11 pt, alto mínimo 82 px.
    return contenedor("v02Kpis", 24, 72, 1232, 96, 1000, 1, {
        "visualType": "cardVisual",
        "query": {"queryState": {"Data": {"projections": [
            medida("Ventas", "Ventas"),
            medida("Ventas", "Utilidad"),
            medida("Ventas", "Margen %"),
        ]}}},
        # Colores de marca por visual: value/label/accentBar de cardVisual no se heredan del tema.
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


def v_tendencia():
    return contenedor("v03TendenciaVentas", 24, 184, 1232, 248, 1000, 2, {
        "visualType": "lineChart",
        "query": {"queryState": {
            "Category": {"projections": [columna("Fecha", "Inicio de mes")]},
            "Y": {"projections": [medida("Ventas", "Ventas")]},
        }},
        "visualContainerObjects": titulo("Tendencia mensual de ventas"),
    })


def v_pais():
    # Barras horizontales: el país más vendido arriba (orden descendente por Ventas).
    return contenedor("v04VentasPais", 24, 448, 608, 248, 1000, 3, {
        "visualType": "clusteredBarChart",
        "query": {
            "queryState": {
                "Category": {"projections": [columna("Ventas", "País")]},
                "Y": {"projections": [medida("Ventas", "Ventas")]},
            },
            "sortDefinition": orden_por_medida("Ventas", "Ventas"),
        },
        "visualContainerObjects": titulo("Ventas por país"),
    })


def v_segmento():
    # Barras horizontales (antes dona): con 5 segmentos se comparan mejor por largo que por ángulo.
    return contenedor("v05VentasSegmento", 648, 448, 608, 248, 1000, 4, {
        "visualType": "clusteredBarChart",
        "query": {
            "queryState": {
                "Category": {"projections": [columna("Ventas", "Segmento")]},
                "Y": {"projections": [medida("Ventas", "Ventas")]},
            },
            "sortDefinition": orden_por_medida("Ventas", "Ventas"),
        },
        "visualContainerObjects": titulo("Ventas por segmento"),
    })


def v_filtro_anio():
    # Segmentador de Año arriba a la derecha, a la altura del título. Desplegable (el modo
    # HorizontalList se veía como lista vertical con scroll en 56 px); filtra toda la página.
    # Sin selección = todos los años. Sincronizado con la página «Rentabilidad» (mismo syncGroup,
    # mismo tipo de visual y misma columna; regla de slicers-part-02.md de Microsoft).
    return contenedor("v06FiltroAnio", 1000, 8, 256, 56, 2000, 5, {
        "visualType": "slicer",
        "syncGroup": {"groupName": "FiltroAnio", "fieldChanges": True, "filterChanges": True},
        "query": {"queryState": {"Values": {"projections": [columna("Fecha", "Año")]}}},
        "objects": {
            "data": [{"properties": {"mode": texto("Dropdown")}}],
            "selection": [{"properties": {
                "selectAllCheckboxEnabled": lit("false"),
                "singleSelect": lit("false"),
            }}],
            "header": [{"properties": {
                "show": lit("true"),
                "text": texto("Año"),
                "textSize": lit("9D"),
                "fontColor": color(NAVY),
            }}],
            "items": [{"properties": {"textSize": lit("10D"), "fontColor": color(NAVY)}}],
        },
        "visualContainerObjects": {
            "background": [{"properties": {"show": lit("false")}}],
            "border": [{"properties": {"show": lit("false")}}],
            "dropShadow": [{"properties": {"show": lit("false")}}],
            "padding": [{"properties": {k: lit("0D") for k in ("top", "bottom", "left", "right")}}],
        },
    })


VISUALES = [v_titulo, v_kpis, v_tendencia, v_pais, v_segmento, v_filtro_anio]


# ---------- chequeos propios (lección 17) ----------
def chequear(visuales):
    rects = []
    for v in visuales:
        p = v["position"]
        assert p["x"] >= 0 and p["y"] >= 0, v["name"]
        assert p["x"] + p["width"] <= ANCHO and p["y"] + p["height"] <= ALTO, f"{v['name']} fuera del lienzo"
        assert all(p[k] % 8 == 0 for k in ("x", "y", "width")), f"{v['name']} fuera de la grilla de 8 px"
        rects.append((v["name"], p["x"], p["y"], p["x"] + p["width"], p["y"] + p["height"]))
    for i, a in enumerate(rects):
        for b in rects[i + 1:]:
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                raise AssertionError(f"Solape: {a[0]} y {b[0]}")


def escribir(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    visuales = [f() for f in VISUALES]
    chequear(visuales)

    carpeta = REPORTE / "pages" / PAGINA
    if carpeta.exists():
        shutil.rmtree(carpeta)
    escribir(carpeta / "page.json", {
        "$schema": SCHEMA_PAGINA,
        "name": PAGINA,
        "displayName": "Resumen",
        "displayOption": "FitToPage",
        "height": ALTO,
        "width": ANCHO,
    })
    for v in visuales:
        escribir(carpeta / "visuals" / v["name"] / "visual.json", v)

    ruta_pages = REPORTE / "pages" / "pages.json"
    pages = json.loads(ruta_pages.read_text(encoding="utf-8"))

    # Quita las páginas vacías (sin ningún visual), como la «Página 1» que crea Desktop.
    vacias = []
    for p in pages.get("pageOrder", []):
        carpeta_p = REPORTE / "pages" / p
        if p != PAGINA and carpeta_p.is_dir() and not any(carpeta_p.glob("visuals/*/visual.json")):
            shutil.rmtree(carpeta_p)
            vacias.append(p)
    if vacias:
        print(f"Páginas vacías eliminadas: {vacias}")

    orden = [p for p in pages.get("pageOrder", []) if p != PAGINA and p not in vacias]
    pages["pageOrder"] = [PAGINA] + orden
    pages["activePageName"] = PAGINA
    escribir(ruta_pages, pages)
    print(f"OK: {PAGINA} con {len(visuales)} visuales; orden de páginas {pages['pageOrder']}")


if __name__ == "__main__":
    main()
