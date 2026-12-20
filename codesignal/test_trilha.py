"""Descubra as aulas numeradas sem confundir os módulos de mesmo nome."""

import ast
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def load_tests(loader, tests, pattern):
    # O unittest não percorre sozinho pastas como 01-posicao-vogais.
    for grupo in ("fundamentos", "desafios"):
        for pasta in sorted((RAIZ / grupo).glob("[0-9][0-9]-*")):
            modulo = f"{grupo}.{pasta.name}.test_solucao"
            if __package__:
                modulo = f"{__package__}.{modulo}"
            tests.addTests(loader.loadTestsFromName(modulo))
    return tests


class TestRestricoes(unittest.TestCase):
    def test_desafios_sem_metodos_de_string(self):
        for arquivo in sorted((RAIZ / "desafios").glob("*/solucao.py")):
            with self.subTest(aula=arquivo.parent.name):
                arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
                for no in ast.walk(arvore):
                    if not isinstance(no, ast.Call):
                        continue
                    if isinstance(no.func, ast.Attribute):
                        self.assertNotIn(no.func.attr, {
                            "join", "replace", "lower", "upper", "swapcase",
                            "isalpha", "reverse", "casefold",
                        })
                    elif isinstance(no.func, ast.Name):
                        self.assertNotEqual(no.func.id, "reversed")
