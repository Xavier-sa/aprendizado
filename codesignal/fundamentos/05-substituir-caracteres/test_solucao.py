import unittest

if __package__:
    from .solucao import substituir_caracteres
else:
    from solucao import substituir_caracteres


class TestCasosDaAula(unittest.TestCase):
    def test_caixa(self):
        self.assertEqual(substituir_caracteres("Olá Mundo", "o", "0"), 'Olá Mund0')

    def test_repetidos(self):
        self.assertEqual(substituir_caracteres("arara", "a", "e"), 'erere')

    def test_ausente(self):
        self.assertEqual(substituir_caracteres("sol", "x", "z"), 'sol')

    def test_vazio(self):
        self.assertEqual(substituir_caracteres("", "a", "b"), '')


if __name__ == "__main__":
    unittest.main()
