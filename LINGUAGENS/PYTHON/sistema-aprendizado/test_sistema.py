import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import PASTA, SistemaAprendizado


class TestSistema(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.pasta = Path(temporaria.name)
        shutil.copy(PASTA / "conceitos.csv", self.pasta)
        self.sistema = SistemaAprendizado(self.pasta)
        saida = patch("sys.stdout", new_callable=io.StringIO)
        self.saida = saida.start()
        self.addCleanup(saida.stop)

    def test_estudo_e_revisao(self):
        respostas = list("ABBABABAA")
        with patch("builtins.input", side_effect=respostas):
            self.sistema.estudar()
        retomada = SistemaAprendizado(self.pasta)
        self.assertEqual(retomada.progresso["pontos"], 190)
        self.assertEqual(len(retomada.progresso["conceitos_dominados"]), 9)
        with patch("builtins.input", side_effect=respostas):
            retomada.estudar()
        self.assertEqual(retomada.progresso["pontos"], 190)
        self.assertEqual(len(retomada.historico["acertos"]), 18)

    def test_texto_longo_nao_pontua_em_else_ou_for(self):
        for item in self.sistema.conceitos:
            if item["CONCEITO"] in ("Estrutura ELSE", "Loop FOR"):
                with patch("builtins.input", side_effect=["texto aleatório com mais de dez letras", "A"]):
                    self.assertFalse(self.sistema.perguntar(
                        item["CONCEITO"], item["PERGUNTA"], item["A"], item["B"], item["GABARITO"]
                    ))
        retomada = SistemaAprendizado(self.pasta)
        self.assertEqual(len(retomada.historico["erros"]), 2)
        self.assertEqual(retomada.historico["acertos"], [])

    def test_teste_de_nivel_exige_alternativa_exata(self):
        self.sistema.progresso["pontos"] = 50
        with patch("builtins.input", side_effect=["while", "B", "%", "A", "int", "A", "append", "B"]):
            self.sistema.teste_dominio()
        self.assertEqual(self.sistema.progresso["nivel"], 1)
        with patch("builtins.input", side_effect=["a", " B ", "B", "B"]):
            self.sistema.teste_dominio()
        self.assertEqual(SistemaAprendizado(self.pasta).progresso["nivel"], 2)

    def test_dica_e_entrada_invalida_nao_gastam_tentativas(self):
        with patch("builtins.input", side_effect=["dica", "?", "0", "1", "5"]):
            self.sistema.desafios()
        retomada = SistemaAprendizado(self.pasta)
        self.assertEqual(retomada.progresso["pontos"], 25)
        self.assertEqual(len(retomada.historico["erros"]), 2)
        retomada.relatorio()
        self.assertIn("1/3", self.saida.getvalue())

    def test_progresso_invalido_nao_e_sobrescrito(self):
        arquivo = self.pasta / "progresso.json"
        arquivo.write_text("{", encoding="utf-8")
        with self.assertRaises(ValueError):
            SistemaAprendizado(self.pasta)
        self.assertEqual(arquivo.read_text(encoding="utf-8"), "{")

    def test_cadastro_sem_gabarito_e_rejeitado(self):
        arquivo = self.pasta / "conceitos.csv"
        with arquivo.open("a", encoding="utf-8") as csvfile:
            csvfile.write("Extra,Controle,1,exemplo,explicação,pergunta,a,b,\n")
        with self.assertRaisesRegex(ValueError, "linha 11"):
            SistemaAprendizado(self.pasta)


if __name__ == "__main__":
    unittest.main()
