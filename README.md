# Demo rápida: dashboard de Power BI con Claude Code

Demo de 15–20 minutos: a partir de un Excel, se le pide a **Claude Code** un dashboard de Power BI en lenguaje natural y luego se itera con pedidos cortos. Usa el flujo y las skills de **SkillsPowerBi** (Datalized) sobre las herramientas oficiales de Microsoft.

## Requisito

Haber terminado la guía de instalación (`guia-instalacion.html` del repo SkillsPowerBi): en Claude Code, «verifica el entorno» debe terminar con código 0.

## Cómo hacer la demo

Abre **`demo-rapida.html`** en el navegador y sigue las láminas (botón «Presentar»; cada pedido para Claude Code tiene un botón «Copiar»).

## Contenido

```
demo-powerbi/
├─ demo-rapida.html            guía paso a paso de la demo
├─ datos/Financial Sample.xlsx dataset (muestra de Microsoft para Power BI)
├─ dashboard/                  aquí se guarda Ventas.pbip durante la demo
└─ docs/proyecto.md            decisiones y lo que construye Claude Code
```

## Datos

**Financial Sample** de Microsoft: una tabla (`financials`), 700 filas, 16 columnas, años 2013–2014, productos ficticios. El Excel se incluye solo para facilitar la demo; pertenece a Microsoft.

- **Fuente oficial:** [Financial Sample para Power BI (Microsoft Learn)](https://learn.microsoft.com/power-bi/create-reports/sample-financial-download)
- **Descarga directa:** https://go.microsoft.com/fwlink/?LinkID=521962
