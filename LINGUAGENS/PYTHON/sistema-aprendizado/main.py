"""Estudo de Python pelo terminal, com conceitos em CSV e progresso local."""

import csv
import json
from datetime import datetime
from pathlib import Path

PASTA = Path(__file__).resolve().parent
DESAFIOS = [
    ("Loop WHILE", "Quantos números são impressos ao contar de 1 a 5, inclusive?",
     "n = 1\nwhile n <= 5:\n    print(n)\n    n += 1", 5),
    ("Loop FOR com IF", "Qual é a soma dos pares de 1 a 10?",
     "soma = 0\nfor n in range(1, 11):\n    if n % 2 == 0:\n        soma += n", 30),
    ("Fatorial", "Quanto vale o fatorial de 5?",
     "produto = 1\nfor n in range(1, 6):\n    produto *= n", 120),
]
PROVA = [
    ("Como iniciar um laço sem condição de parada?", "while True:", "while False:", "A"),
    ("Como verificar se n é par?", "n % 2 == 1", "n % 2 == 0", "B"),
    ("Qual expressão transforma '42' em um inteiro?", "str('42')", "int('42')", "B"),
    ("Como acrescentar 5 ao fim de uma lista?", "lista.append(5)", "lista.remove(5)", "A"),
]


def carregar_conceitos(arquivo):
    with arquivo.open(encoding="utf-8-sig", newline="") as csvfile:
        conceitos = list(csv.DictReader(csvfile))
    if not conceitos:
        raise ValueError("A base de conceitos está vazia.")
    nomes = set()
    for linha, item in enumerate(conceitos, 2):
        campos = ("CONCEITO", "TIPO", "DIFICULDADE", "EXEMPLO", "EXPLICACAO",
                  "PERGUNTA", "A", "B", "GABARITO")
        if (None in item or not all((item.get(c) or "").strip() for c in campos)
                or item["GABARITO"] not in ("A", "B") or item["A"] == item["B"]
                or item["DIFICULDADE"] not in ("1", "2", "3", "4")
                or item["CONCEITO"] in nomes):
            raise ValueError(f"Confira a linha {linha} de {arquivo.name}.")
        nomes.add(item["CONCEITO"])
    return conceitos


def ler_json(arquivo, inicial):
    if not arquivo.exists():
        return inicial
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    if not isinstance(dados, dict) or not all(
        isinstance(dados.get(k), type(v)) for k, v in inicial.items()
    ):
        raise ValueError(f"Formato inválido em {arquivo.name}.")
    return dados


def gravar_json(arquivo, dados):
    temporario = arquivo.with_suffix(".json.tmp")
    temporario.write_text(json.dumps(dados, indent=4, ensure_ascii=False), encoding="utf-8")
    temporario.replace(arquivo)


def agora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class SistemaAprendizado:
    def __init__(self, pasta=PASTA):
        self.pasta = pasta
        self.conceitos = carregar_conceitos(pasta / "conceitos.csv")
        self.progresso = ler_json(pasta / "progresso.json", {
            "nivel": 1, "pontos": 0, "conceitos_dominados": [],
        })
        self.historico = ler_json(pasta / "historico.json", {
            "acertos": [], "erros": [], "tentativas_por_conceito": {},
        })

    def salvar(self):
        self.progresso["ultima_atualizacao"] = agora()
        gravar_json(self.pasta / "progresso.json", self.progresso)

    def registrar(self, conceito, pergunta, resposta, correta):
        registro = {"conceito": conceito, "pergunta": pergunta, "data": agora()}
        acerto = resposta == correta
        if acerto:
            self.historico["acertos"].append(registro)
        else:
            registro.update(resposta_usuario=resposta, resposta_correta=correta)
            self.historico["erros"].append(registro)
            erros = self.historico["tentativas_por_conceito"]
            erros[conceito] = erros.get(conceito, 0) + 1
        gravar_json(self.pasta / "historico.json", self.historico)
        return acerto

    def perguntar(self, conceito, pergunta, a, b, gabarito):
        print(f"{pergunta}\nA) {a}\nB) {b}")
        while True:
            escolha = input("Resposta [A/B]: ").strip().upper()
            if escolha in ("A", "B"):
                break
            print("Digite apenas A ou B.")
        opcoes = {"A": a, "B": b}
        acerto = self.registrar(conceito, pergunta, opcoes[escolha], opcoes[gabarito])
        print("Correto!" if acerto else f"Resposta correta: {gabarito}) {opcoes[gabarito]}")
        return acerto

    def estudar(self):
        dominados = self.progresso["conceitos_dominados"]
        pendentes = [c for c in self.conceitos if c["CONCEITO"] not in dominados]
        if not pendentes:
            print("Você concluiu os conceitos. Agora pode revisar sem pontuar de novo.")
        for item in pendentes or self.conceitos:
            nome = item["CONCEITO"]
            print(f"\n{nome} · {item['TIPO']} · dificuldade {item['DIFICULDADE']}")
            print(item["EXEMPLO"], item["EXPLICACAO"], sep="\n")
            if not self.perguntar(nome, item["PERGUNTA"], item["A"], item["B"], item["GABARITO"]):
                print("Releia o exemplo e tente novamente pelo menu.")
                break
            if nome not in dominados:
                dominados.append(nome)
                pontos = 10 * int(item["DIFICULDADE"])
                self.progresso["pontos"] += pontos
                self.salvar()
                print(f"+{pontos} pontos")

    def desafios(self):
        for conceito, pergunta, dica, resposta in DESAFIOS[:self.progresso["nivel"]]:
            print(pergunta)
            tentativas = 3
            while tentativas:
                valor = input("Digite um número ou dica: ").strip()
                if valor.lower() == "dica":
                    print(dica)
                    continue
                try:
                    numero = int(valor)
                except ValueError:
                    print("Digite um número inteiro.")
                    continue
                if self.registrar(conceito, pergunta, str(numero), str(resposta)):
                    self.progresso["pontos"] += 25
                    self.salvar()
                    print("Correto! +25 pontos")
                    break
                tentativas -= 1
                print(f"Tentativas restantes: {tentativas}")
            else:
                print(f"Resposta: {resposta}\n{dica}")

    def teste_dominio(self):
        nivel = self.progresso["nivel"]
        minimo = nivel * 50
        if self.progresso["pontos"] < minimo:
            print(f"Você precisa de {minimo} pontos para fazer o teste.")
            return
        acertos = sum(self.perguntar("Teste de domínio", *questao) for questao in PROVA)
        print(f"Acertos: {acertos}/{len(PROVA)}")
        if acertos >= 3:
            self.progresso["nivel"] += 1
            self.salvar()
            print(f"Você chegou ao nível {nivel + 1}!")

    def relatorio(self):
        acertos = len(self.historico["acertos"])
        erros = self.historico["erros"]
        total = acertos + len(erros)
        if not total:
            print("Nenhuma resposta registrada.")
            return
        print(f"Acertos: {acertos}/{total} ({acertos / total:.1%})")
        contagem = self.historico["tentativas_por_conceito"]
        for nome in sorted(contagem, key=contagem.get, reverse=True)[:5]:
            print(f"{nome} · {contagem[nome]} erro(s)")
        for erro in erros[-5:]:
            print(f"\n{erro['data']} · {erro['conceito']} · {erro['pergunta']}")
            print(f"Sua resposta: {erro['resposta_usuario']} | Gabarito: {erro['resposta_correta']}")

    def executar(self):
        while True:
            print(f"\nPython · Nível {self.progresso['nivel']} · {self.progresso['pontos']} pontos")
            print("1. Estudar conceitos   2. Desafios práticos   3. Ver progresso")
            print("4. Teste de domínio    5. Salvar progresso    6. Consultar conceitos")
            print("7. Relatório de erros  8. Sair")
            opcao = input("Escolha: ").strip()
            if opcao == "1":
                self.estudar()
            elif opcao == "2":
                self.desafios()
            elif opcao == "3":
                print("Concluídos:", ", ".join(self.progresso["conceitos_dominados"]) or "nenhum")
            elif opcao == "4":
                self.teste_dominio()
            elif opcao == "5":
                self.salvar()
                print("Progresso salvo.")
            elif opcao == "6":
                for item in self.conceitos:
                    print(f"{item['CONCEITO']} · {item['EXEMPLO']} · {item['EXPLICACAO']}")
            elif opcao == "7":
                self.relatorio()
            elif opcao == "8":
                self.salvar()
                return
            else:
                print("Escolha de 1 a 8.")


if __name__ == "__main__":
    try:
        SistemaAprendizado().executar()
    except (EOFError, KeyboardInterrupt):
        print("\nSessão encerrada.")
    except (OSError, ValueError) as erro:
        raise SystemExit(f"Confira os arquivos de estudo: {erro}")
