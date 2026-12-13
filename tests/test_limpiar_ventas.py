"""Pruebas de normalización y del contrato de la interfaz de consola."""

import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from limpiar_ventas import clean_sales, write_sales

ROOT = Path(__file__).resolve().parents[1]
HEADER = "id_venta,fecha,importe\n"


class PipelineTests(unittest.TestCase):
    def test_formats_and_semantic_duplicates(self):
        source = io.StringIO(
            HEADER
            + 'a-1,01/10/2026,"12,50"\n'
            + "A-1,2026-10-01,12.5\n"
            + "A-1,2026-10-01,20\n"
        )
        sales, rejected = clean_sales(source)
        destination = io.StringIO()
        write_sales(destination, sales)
        self.assertEqual(destination.getvalue(), HEADER + "A-1,2026-10-01,12.50\n")
        self.assertEqual(rejected, {"duplicado_exacto": 1, "id_en_conflicto": 1})

    def test_bad_rows_do_not_reserve_an_id(self):
        source = io.StringIO(
            HEADER
            + "A-1,2026-02-29,20\n"
            + "A-1,2024-02-29,20\n"
            + "=A1,2024-02-29,10\n"
            + "A-2,2024-02-29,NaN\n"
            + "A-3,2024-02-29,0\n"
            + "A-4,2024-02-29\n"
        )
        sales, rejected = clean_sales(source)
        self.assertEqual([sale.sale_id for sale in sales], ["A-1"])
        self.assertEqual(
            rejected,
            {
                "fecha_invalida": 1,
                "id_invalido": 1,
                "importe_invalido": 2,
                "columnas_incorrectas": 1,
            },
        )

    def test_schema_is_required(self):
        for text in ("", "importe,fecha,id_venta\n"):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, "cabecera"):
                    clean_sales(io.StringIO(text))


class CLITests(unittest.TestCase):
    def run_cli(self, source: Path, destination: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(ROOT / "limpiar_ventas.py"), str(source), str(destination)],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    def test_example_produces_csv_and_explicit_reconciliation(self):
        with tempfile.TemporaryDirectory() as work_dir:
            destination = Path(work_dir) / "clean.csv"
            result = self.run_cli(ROOT / "examples" / "ventas.csv", destination)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["filas_leidas"], 7)
            self.assertEqual(report["filas_validas"], 3)
            self.assertEqual(report["filas_rechazadas"], 4)
            self.assertEqual(sum(report["motivos"].values()), 4)
            self.assertEqual(report["importe_total"], "30.55")
            self.assertIn("A-05,2026-10-04,10.05", destination.read_text(encoding="utf-8"))

    def test_refuses_to_overwrite_an_existing_file(self):
        with tempfile.TemporaryDirectory() as work_dir:
            destination = Path(work_dir) / "existing.csv"
            destination.write_text("original", encoding="utf-8")
            result = self.run_cli(ROOT / "examples" / "ventas.csv", destination)
            self.assertEqual(result.returncode, 2)
            self.assertIn("ya existe", result.stderr)
            self.assertEqual(destination.read_text(encoding="utf-8"), "original")

    def test_broken_csv_leaves_no_output(self):
        with tempfile.TemporaryDirectory() as work_dir:
            source = Path(work_dir) / "broken.csv"
            source.write_text(HEADER + 'A-1,2024-02-29,"10\n', encoding="utf-8")
            destination = Path(work_dir) / "clean.csv"
            result = self.run_cli(source, destination)
            self.assertEqual(result.returncode, 2)
            self.assertTrue(result.stderr)
            self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()
