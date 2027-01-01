import unittest

if __package__:
    from .solucao import inverter_string
else:
    from solucao import inverter_string


class TestCasosDaAula(unittest.TestCase):
    def test_palavra(self):
        self.assertEqual(inverter_string("Python"), 'nohtyP')

    def test_vazio(self):
        self.assertEqual(inverter_string(""), '')

    def test_espacos(self):
        self.assertEqual(inverter_string("a b"), 'b a')

    def test_uma_letra(self):
        self.assertEqual(inverter_string("x"), 'x')


if __name__ == "__main__":
    unittest.main()
