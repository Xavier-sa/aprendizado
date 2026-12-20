import unittest

if __package__:
    from .solucao import solution
else:
    from solucao import solution


class SolutionTests(unittest.TestCase):
    def test1(self):
        self.assertEqual(solution("abcdef"), "badcfe")

    def test2(self):
        self.assertEqual(solution("hello"), "ehllo")

    def test3(self):
        self.assertEqual(solution("H"), "H")

    def test4(self):
        self.assertEqual(solution(""), "")

    def test5(self):
        self.assertEqual(solution("123456"), "214365")

    def test6(self):
        self.assertEqual(solution("!@#$%^&"), "@!$#^%&")

    def test7(self):
        self.assertEqual(solution("abcde"*20), "badcaecbed"*10)

    def test8(self):
        self.assertEqual(solution("!!!!!"), "!!!!!")

    def test9(self):
        self.assertEqual(solution("a"*99 + "b"), ("a"*98) + "ba")


class TestCasosDaAula(unittest.TestCase):
    def test_impar(self):
        self.assertEqual(solution("abcde"), 'badce')

    def test_espacos(self):
        self.assertEqual(solution("a b!"), ' a!b')

    def test_acentos(self):
        self.assertEqual(solution("áçã"), 'çáã')


if __name__ == "__main__":
    unittest.main()
