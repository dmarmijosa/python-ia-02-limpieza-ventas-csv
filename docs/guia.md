# Guía práctica: de datos crudos a datos comparables

## 1. Inspecciona la muestra

Abre `examples/ventas.csv` en un editor de texto. En la primera fila de datos, la coma pertenece al importe porque el campo está entre comillas. No uses `split(",")`: no implementa las reglas de un CSV.

## 2. Sigue el recorrido de una fila

La CLI llama a `clean_sales()`, que usa `csv.reader`; después `parse_sale()` convierte la fecha a `datetime.date` y el importe a `Decimal`. Así, `01/10/2026` y `2026-10-01` son el mismo día, y `12,50` y `12.5` representan el mismo importe sin depender de la aritmética binaria de `float`. Verifica la igualdad de los dos registros `A-01`.

## 3. Comprueba el informe

La suma de los motivos coincide con el número de descartes. Válidas más descartadas coincide con el número de registros leídos sin la cabecera. Para una fila con varios problemas se cuenta el primero que detecta el programa. Una estructura de CSV ilegible detiene la ejecución: no se crea una salida con resultados parciales por un error de lectura.

## Decisiones y límites

- Los conflictos conservan la primera fila válida; **no** significa que sea la más precisa. En producción, contrasta ambos registros con una fuente autorizada antes de utilizar el total en decisiones.
- La muestra es inventada. No pruebes con datos de clientes y no subas CSV privados al repositorio. El resumen no imprime los datos rechazados.
- El programa conserva en memoria una venta por ID y escribe para el nivel del ejercicio, no para cargas masivas ni procesos concurrentes. Si el almacenamiento falla mientras escribe, puede quedar una salida incompleta; no la reutilices.
- Las devoluciones, monedas múltiples, zonas horarias, formatos locales adicionales y deduplicación entre archivos no están contemplados.

## Ejercicio

Copia la muestra y añade un importe con tres decimales, una fecha bisiesta válida y un conflicto de ID. Predice los contadores antes de ejecutar. Después añade una prueba para tu regla preferida de conflictos (por ejemplo, poner en cuarentena todas las filas de un mismo ID) y explica en el README cómo cambiarían el total y los descartes.
