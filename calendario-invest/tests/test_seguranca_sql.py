"""Verificação local do uso de SQL pelo Calendário Invest, sem abrir conexões."""

import ast
from pathlib import Path
import unittest


PROJETO = Path(__file__).resolve().parents[1]
OPERACOES = {"execute", "executemany", "executescript", "copy", "execute_batch", "execute_values"}


def revisar_sql(codigo):
    """Retorne o número de operações examinadas e as linhas que precisam de revisão."""
    total = 0
    alertas = []
    for chamada in ast.walk(ast.parse(codigo)):
        if not isinstance(chamada, ast.Call):
            continue
        funcao = chamada.func
        nome = funcao.attr if isinstance(funcao, ast.Attribute) else getattr(funcao, "id", None)
        if nome == "copy" and not chamada.args and not chamada.keywords:
            continue
        if nome not in OPERACOES:
            continue
        total += 1
        argumentos = {arg.arg: arg.value for arg in chamada.keywords}
        posicao = 1 if nome in {"execute_batch", "execute_values"} else 0
        consulta = chamada.args[posicao] if len(chamada.args) > posicao else argumentos.get("query")
        if not isinstance(consulta, ast.Constant) or not isinstance(consulta.value, str):
            alertas.append((chamada.lineno, "Use uma consulta SQL literal e passe os valores separadamente."))
            continue
        if nome in {"execute", "executemany"}:
            parametros = chamada.args[1] if len(chamada.args) > 1 else argumentos.get("params")
            quantidade = consulta.value.count("%s")
            if quantidade and parametros is None:
                alertas.append((chamada.lineno, "Faltam os parâmetros do SQL."))
            elif nome == "execute" and isinstance(parametros, (ast.List, ast.Tuple)):
                if quantidade != len(parametros.elts):
                    alertas.append((chamada.lineno, "Confira os marcadores %s e a quantidade de valores."))
    return total, alertas


class ProtecaoSQL(unittest.TestCase):
    def test_consultas_do_projeto_usam_sql_literal(self):
        arquivos = sorted(PROJETO.glob("*.py")) + sorted((PROJETO / "scripts").rglob("*.py"))
        total = 0
        alertas = []
        for arquivo in arquivos:
            quantidade, problemas = revisar_sql(arquivo.read_text(encoding="utf-8-sig"))
            total += quantidade
            for linha, mensagem in problemas:
                alertas.append(f"{arquivo.relative_to(PROJETO)}:{linha} {mensagem}")
        self.assertGreater(total, 0, "Confira os diretórios analisados.")
        self.assertFalse(alertas, "\n".join(alertas))
        print(f"SQL: {total} chamadas verificadas em {len(arquivos)} arquivos Python.")

    def test_regra_distingue_sql_fixo_de_texto_calculado(self):
        for exemplo in (
            "db.execute(consulta)",
            "db.execute(query=texto)",
            "db.execute(prefixo + complemento)",
            "db.execute(modelo.format(valor))",
            "db.executemany(f'{texto}', linhas)",
            "db.execute('SELECT %s')",
            "db.execute('SELECT %s, %s', (valor,))",
        ):
            with self.subTest(exemplo=exemplo):
                self.assertTrue(revisar_sql(exemplo)[1])
        for exemplo in ("db.execute('SELECT 1')", "db.execute('SELECT %s', (valor,))"):
            self.assertEqual(revisar_sql(exemplo), (1, []))
