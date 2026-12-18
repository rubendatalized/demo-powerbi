"""Tema Datalized para el reporte Ventas.

Escribe StaticResources/RegisteredResources/Datalized-<guid>.json y lo registra en
definition/report.json (themeCollection.customTheme + resourcePackages).
En cada ejecución rota el <guid> (Desktop cachea los temas por nombre de archivo).

Uso (desde la raíz del repo):
    python dashboard/generador/tema_datalized.py

Colores oficiales de Datalized:
- Mint #5DC0A0: primera serie, KPIs y acentos.
- Navy #0D0F3C: títulos, textos y segunda serie.
- Mint oscuro #2A7A64: series adicionales y resaltados.
Los tonos derivados salen de `powerbi-report-author theme shade-color`.
"""
import json
import uuid
from pathlib import Path

REPORTE = Path(__file__).resolve().parents[1] / "Ventas.Report"
NOMBRE_TEMA = "Datalized"
SCHEMA = ("https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/"
          "Report%20Theme%20JSON%20Schema/reportThemeSchema-2.160.json")

MINT, NAVY, MINT_OSCURO = "#5DC0A0", "#0D0F3C", "#2A7A64"
MINT_50, MINT_80 = "#AEE0D0", "#DFF2EC"        # tintes de Mint (+0.5, +0.8)
NAVY_40, NAVY_85 = "#6E6F8A", "#DBDBE2"        # tintes de Navy (+0.4, +0.85)


def solido(color):
    return {"solid": {"color": color}}


def tema(nombre_archivo):
    return {
        "$schema": SCHEMA,
        "name": nombre_archivo,
        # Orden de series: 1.ª Mint (barras y línea de esta página), 2.ª Navy, luego Mint oscuro y tintes.
        "dataColors": [MINT, NAVY, MINT_OSCURO, MINT_50, NAVY_40, MINT_80, NAVY_85],
        "good": MINT_OSCURO,
        "neutral": "#D9B300",
        "bad": "#D64554",
        "maximum": MINT_OSCURO,
        "center": MINT,
        "minimum": MINT_80,
        "null": "#FF7F48",
        "firstLevelElements": NAVY,        # textos principales (textbox, etiquetas)
        "secondLevelElements": NAVY_40,    # ejes y leyendas: Navy aclarado para jerarquía
        "background": "#FFFFFF",
        "tableAccent": MINT,
        "textClasses": {
            "callout": {"fontFace": "Segoe UI Semibold", "color": MINT},
            "title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": NAVY},
            "header": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": NAVY},
            "label": {"fontFace": "Segoe UI", "fontSize": 10, "color": NAVY},
        },
        "visualStyles": {
            "*": {
                "*": {
                    "title": [{"fontColor": solido(NAVY)}],
                }
            },
            # Ojo: accentBar, outline y value.fontColor de cardVisual NO se heredan del tema
            # (guía cardVisual de Microsoft); si se quieren, van en el visual.json.
        },
    }


def main():
    carpeta = REPORTE / "StaticResources" / "RegisteredResources"
    carpeta.mkdir(parents=True, exist_ok=True)

    ruta_report = REPORTE / "definition" / "report.json"
    report = json.loads(ruta_report.read_text(encoding="utf-8"))

    nuevo = f"{NOMBRE_TEMA}-{uuid.uuid4().hex[:8]}.json"
    previos = sorted(carpeta.glob(f"{NOMBRE_TEMA}-*.json"))
    contenido = json.dumps(tema(nuevo), ensure_ascii=False, indent=2) + "\n"
    if previos:
        # Rotar el GUID: renombrar el archivo existente y actualizar su contenido.
        previos[0].rename(carpeta / nuevo)
        for sobrante in previos[1:]:
            sobrante.unlink()
    (carpeta / nuevo).write_text(contenido, encoding="utf-8")

    coleccion = report.setdefault("themeCollection", {})
    base = coleccion.get("baseTheme", {})
    coleccion["customTheme"] = {
        "name": nuevo,
        "reportVersionAtImport": base.get("reportVersionAtImport", {}),
        "type": "RegisteredResources",
    }

    paquetes = report.setdefault("resourcePackages", [])
    registrados = next((p for p in paquetes if p.get("type") == "RegisteredResources"), None)
    if registrados is None:
        registrados = {"name": "RegisteredResources", "type": "RegisteredResources", "items": []}
        paquetes.append(registrados)
    registrados["items"] = [i for i in registrados.get("items", [])
                            if not (i.get("type") == "CustomTheme" and i.get("name", "").startswith(NOMBRE_TEMA + "-"))]
    registrados["items"].append({"name": nuevo, "path": nuevo, "type": "CustomTheme"})

    ruta_report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK: tema {nuevo} registrado en report.json")


if __name__ == "__main__":
    main()
