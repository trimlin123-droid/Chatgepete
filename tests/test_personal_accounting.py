import tempfile
import unittest

from personal_accounting import ContabilidadDB


class ContabilidadDBTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db")
        self.db = ContabilidadDB(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.close()

    def test_agregar_y_resumen(self) -> None:
        self.db.agregar_movimiento("ingreso", 1200.0, "salario", "Pago mensual", "2026-01-10")
        self.db.agregar_movimiento("gasto", 300.0, "renta", "Alquiler", "2026-01-11")

        resumen = self.db.resumen()
        self.assertEqual(resumen["ingresos"], 1200.0)
        self.assertEqual(resumen["gastos"], 300.0)
        self.assertEqual(resumen["balance"], 900.0)

    def test_filtro_fechas(self) -> None:
        self.db.agregar_movimiento("ingreso", 1000.0, "freelance", "Proyecto A", "2026-01-01")
        self.db.agregar_movimiento("gasto", 250.0, "comida", "Supermercado", "2026-01-15")
        self.db.agregar_movimiento("gasto", 150.0, "transporte", "Gasolina", "2026-02-01")

        enero = self.db.resumen(desde="2026-01-01", hasta="2026-01-31")
        self.assertEqual(enero["ingresos"], 1000.0)
        self.assertEqual(enero["gastos"], 250.0)
        self.assertEqual(enero["balance"], 750.0)


if __name__ == "__main__":
    unittest.main()
