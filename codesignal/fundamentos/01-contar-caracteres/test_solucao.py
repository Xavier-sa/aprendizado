import unittest

if __package__:
    from .solucao import contar_caracteres
else:
    from solucao import contar_caracteres


class TestCasosDaAula(unittest.TestCase):
    def test_com_espaco(self):
        self.assertEqual(contar_caracteres("Olá Mundo"), 9)

    def test_vazio(self):
        self.assertEqual(contar_caracteres(""), 0)

    def test_sinais(self):
        self.assertEqual(contar_caracteres(" a!"), 3)


if __name__ == "__main__":
    unittest.main()
