import unittest

if __package__:
    from .solucao import remover_vogais
else:
    from solucao import remover_vogais


class TestCasosDaAula(unittest.TestCase):
    def test_acentos(self):
        self.assertEqual(remover_vogais("Olá Mundo"), 'l Mnd')

    def test_maiusculas(self):
        self.assertEqual(remover_vogais("ÁGUA E PÃO"), 'G  P')

    def test_cedilha(self):
        self.assertEqual(remover_vogais("ação"), 'ç')

    def test_vazio(self):
        self.assertEqual(remover_vogais(""), '')

    def test_acento_separado(self):
        self.assertEqual(remover_vogais("a\u0301rvore"), 'rvr')


if __name__ == "__main__":
    unittest.main()
