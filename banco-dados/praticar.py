"""Laboratório SQLite em memória. Execute com Python 3, sem pacotes externos."""

import sqlite3
from pathlib import Path

PASTA = Path(__file__).resolve().parent / "sql"


def executar(banco, comando):
    cursor = banco.execute(comando)
    if cursor.description:
        print(" | ".join(coluna[0] for coluna in cursor.description))
        for linha in cursor:
            print(" | ".join("NULL" if valor is None else str(valor) for valor in linha))
    elif cursor.rowcount >= 0:
        print(f"Linhas afetadas: {cursor.rowcount}")


def demonstrar(banco, arquivo):
    comando = ""
    for linha in (PASTA / arquivo).read_text(encoding="utf-8").splitlines():
        if linha.startswith("--"):
            print("\n" + linha[2:].strip())
            continue
        comando += linha + "\n"
        if sqlite3.complete_statement(comando):
            executar(banco, comando)
            comando = ""


def main():
    banco = sqlite3.connect(":memory:", isolation_level=None)
    try:
        for arquivo in ("01-estrutura.sql", "02-dados.sql"):
            banco.executescript((PASTA / arquivo).read_text(encoding="utf-8"))
        demonstrar(banco, "03-consultas.sql")
        print("\nTermine cada comando com ponto e vírgula. Exemplo: SELECT * FROM livro;")
        print("Use .demo para testar alterações ou .sair para encerrar.")
        comando = ""
        while True:
            linha = input("...  " if comando else "SQL> ").strip()
            if linha == ".sair":
                break
            try:
                if linha == ".demo" and not comando:
                    if banco.in_transaction:
                        print("Conclua a transação com COMMIT ou ROLLBACK antes da demonstração.")
                        continue
                    demonstrar(banco, "04-alteracoes.sql")
                elif linha:
                    comando += linha + "\n"
                    if sqlite3.complete_statement(comando):
                        pronto, comando = comando, ""
                        executar(banco, pronto)
            except sqlite3.Error as erro:
                if linha == ".demo" and banco.in_transaction:
                    banco.rollback()
                print(f"SQLite: {erro}")
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        banco.close()


if __name__ == "__main__":
    main()
