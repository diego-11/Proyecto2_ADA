import unittest

from generador_referencia import generar_mzn, parsear_entrada


class ParsearEntradaTests(unittest.TestCase):
    def test_parsea_ciudades_con_nombres_compuestos(self):
        n, ciudades = parsear_entrada("10\n2\nLa Unión 1 9\nSan Pedro 1 4\n")

        self.assertEqual(n, 10)
        self.assertEqual(
            ciudades,
            [("La Unión", 1, 9), ("San Pedro", 1, 4)],
        )

    def test_rechaza_cantidad_de_ciudades_incorrecta(self):
        with self.assertRaisesRegex(ValueError, "Se indicaron M = 2"):
            parsear_entrada("10\n2\nCali 1 2\n")

    def test_rechaza_coordenadas_duplicadas(self):
        with self.assertRaisesRegex(ValueError, "ya hay una ciudad"):
            parsear_entrada("3\n2\nCali 1 1\nBuga 1 1\n")

    def test_genera_modelo_completo_y_escapa_comillas(self):
        codigo = generar_mzn('3\n1\nLa "Villa" 1 2\n')

        self.assertIn('nombre = ["La \\"Villa\\""];', codigo)
        self.assertIn("N = 3;", codigo)
        self.assertNotIn("N = {{N}};", codigo)
        self.assertNotIn("nombre = [{{NOMBRES}}];", codigo)


if __name__ == "__main__":
    unittest.main()
