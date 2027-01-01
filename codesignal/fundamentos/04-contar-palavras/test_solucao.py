import unittest

if __package__:
    from .solucao import contar_palavras
else:
    from solucao import contar_palavras


class TestCasosDaAula(unittest.TestCase):
    def test_frase(self):
        self.assertEqual(contar_palavras("Eu amo programação"), 3)

    def test_espacos(self):
        self.assertEqual(contar_palavras("   "), 0)

    def test_quebras(self):
        self.assertEqual(contar_palavras("a  b\nc\td"), 4)

    def test_pontuacao(self):
        self.assertEqual(contar_palavras("oi,tudo bem?"), 2)


if __name__ == "__main__":
    unittest.main()
