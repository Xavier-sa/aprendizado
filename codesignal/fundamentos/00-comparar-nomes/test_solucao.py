import unittest

if __package__:
    from .solucao import nomes_iguais
else:
    from solucao import nomes_iguais


class TestCasosDaAula(unittest.TestCase):
    def test_iguais(self):
        self.assertEqual(nomes_iguais("Ana", "Ana"), True)

    def test_caixa(self):
        self.assertEqual(nomes_iguais("Ana", "ana"), False)

    def test_espaco(self):
        self.assertEqual(nomes_iguais("Ana", "Ana "), False)


if __name__ == "__main__":
    unittest.main()
