# Limpieza de ventas CSV

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3670A0?logo=python&logoColor=ffdd54)](https://www.python.org/)
[![Pruebas con unittest](https://img.shields.io/badge/Pruebas-unittest-5B6472)](https://docs.python.org/3/library/unittest.html)

Proyecto 02 · Preprocesamiento y calidad de datos en Python. Convierte un CSV de ventas sintéticas en un archivo consistente para análisis, y explica cuántas filas descartó y por qué.

## Ejecutar

Necesitas Python 3.11 o posterior. No hay dependencias externas.

```bash
mkdir -p outputs
python3 limpiar_ventas.py examples/ventas.csv outputs/ventas_limpias.csv
python3 -m unittest discover -s tests -v
```

La ruta de salida no debe existir. Al volver a ejecutar, usa otro nombre. El ejemplo produce:

```csv
id_venta,fecha,importe
A-01,2026-10-01,12.50
A-02,2026-10-02,8.00
A-05,2026-10-04,10.05
```

Por consola se obtiene un resumen JSON: 7 filas leídas, 3 válidas, 4 rechazadas (fecha inválida, importe inválido, duplicado exacto y conflicto de ID) y un total válido de `30.55`.

## Contrato de entrada

- CSV UTF-8, delimitado por comas, con cabecera exacta `id_venta,fecha,importe`. Si un importe tiene coma decimal, debe estar entre comillas.
- Identificadores alfanuméricos con guiones, máximo 40 caracteres, convertidos a mayúsculas.
- Fechas reales en `AAAA-MM-DD` o `DD/MM/AAAA`. La salida usa `AAAA-MM-DD`.
- Importes positivos de hasta nueve dígitos enteros y dos decimales; no admite separadores de miles ni símbolos de moneda.
- Se conserva la primera fila **válida** de cada ID. Si otra fila válida coincide tras normalizar, es duplicado exacto; si difiere, es conflicto.

Un fallo de esquema, lectura o escritura termina con código 2. Los descartes de filas de un CSV legible se reflejan en el informe y no cambian el código de salida. Consulta [la guía práctica](docs/guia.md) para entender las decisiones y extender la herramienta.
