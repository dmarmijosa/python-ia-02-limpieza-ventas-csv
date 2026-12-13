"""Normaliza ventas sintéticas y cuenta por qué se rechazan filas."""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TextIO

COLUMNS = ("id_venta", "fecha", "importe")
SALE_ID_PATTERN = re.compile(r"[A-Z0-9][A-Z0-9-]{0,39}")
AMOUNT_PATTERN = re.compile(r"[0-9]{1,9}(?:[.,][0-9]{1,2})?")


@dataclass(frozen=True)
class Sale:
    sale_id: str
    sale_date: date
    amount: Decimal


def parse_sale(row: list[str]) -> Sale:
    if len(row) != len(COLUMNS):
        raise ValueError("columnas_incorrectas")
    sale_id, raw_date, raw_amount = (value.strip() for value in row)
    sale_id = sale_id.upper()
    if not SALE_ID_PATTERN.fullmatch(sale_id):
        raise ValueError("id_invalido")
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw_date):
            year, month, day = map(int, raw_date.split("-"))
        elif re.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}", raw_date):
            day, month, year = map(int, raw_date.split("/"))
        else:
            raise ValueError
        sale_date = date(year, month, day)
    except ValueError:
        raise ValueError("fecha_invalida") from None
    if not AMOUNT_PATTERN.fullmatch(raw_amount):
        raise ValueError("importe_invalido")
    amount = Decimal(raw_amount.replace(",", "."))
    if amount <= 0:
        raise ValueError("importe_invalido")
    return Sale(sale_id, sale_date, amount)


def clean_sales(source: TextIO) -> tuple[list[Sale], Counter[str]]:
    reader = csv.reader(source, strict=True)
    header = next(reader, None)
    if header is None or tuple(header) != COLUMNS:
        raise ValueError("La cabecera debe ser id_venta,fecha,importe.")
    sales_by_id: dict[str, Sale] = {}
    rejected: Counter[str] = Counter()
    for row in reader:
        try:
            sale = parse_sale(row)
        except ValueError as error:
            rejected[str(error)] += 1
            continue
        previous_sale = sales_by_id.get(sale.sale_id)
        if previous_sale is not None:
            reason = "duplicado_exacto" if previous_sale == sale else "id_en_conflicto"
            rejected[reason] += 1
            continue
        sales_by_id[sale.sale_id] = sale
    return list(sales_by_id.values()), rejected


def write_sales(destination: TextIO, sales: list[Sale]) -> None:
    writer = csv.writer(destination, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(
        (sale.sale_id, sale.sale_date.isoformat(), format(sale.amount, ".2f"))
        for sale in sales
    )


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path, help="CSV UTF-8 de ventas")
    parser.add_argument("salida", type=Path, help="ruta nueva para el CSV válido")
    args = parser.parse_args(arguments)

    try:
        with args.entrada.open(encoding="utf-8-sig", newline="") as source:
            sales, rejected = clean_sales(source)
        # Abrir exclusivamente evita reemplazar la entrada o una salida previa.
        with args.salida.open("x", encoding="utf-8", newline="") as destination:
            write_sales(destination, sales)
    except FileExistsError:
        print("Error: la salida ya existe; escoge otra ruta.", file=sys.stderr)
        return 2
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    rejected_count = sum(rejected.values())
    report = {
        "filas_leidas": len(sales) + rejected_count,
        "filas_validas": len(sales),
        "filas_rechazadas": rejected_count,
        "motivos": dict(sorted(rejected.items())),
        "importe_total": format(sum((sale.amount for sale in sales), Decimal(0)), ".2f"),
    }
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
