# Banco de dados

**A biblioteca tem duas cópias de um livro. Ana levou uma. A outra está livre?**

Você vai responder a essa pergunta de três formas. Primeiro, desenhe o que
precisa guardar. Depois, crie as tabelas. Por fim, consulte os dados com SQL.

[Guia em PDF](pdf/guia-banco-dados.pdf) · [Exercícios e respostas em PDF](pdf/exercicios.pdf)

## Por onde começar

| Quero… | Abrir |
| --- | --- |
| Entender tabela, linha, coluna e chave | [01 · Modelagem](01-modelagem.md) |
| Ler um diagrama | [Biblioteca](diagramas/biblioteca.svg) · [Autoria](diagramas/autoria.svg) |
| Criar uma tabela e praticar SQL | [02 · SQL na prática](02-sql.md) |
| Testar o que aprendi | [20 exercícios e gabarito comentado](exercicios.md) |

## Primeira consulta

Com Python 3 instalado, abra o terminal na pasta
`LINGUAGENS/BANCO_DE_DADOS` e execute
`python3 praticar.py`. No Windows, use `py praticar.py`. O programa usa
o SQLite que acompanha o Python. Você não precisa configurar um servidor.

O laboratório mostra quatro consultas. A última indica que **A02 está livre**.
Quando aparecer `SQL>`, termine cada instrução com ponto e vírgula. Experimente esta:

```sql
SELECT etiqueta FROM exemplar WHERE livro_id = 1 ORDER BY etiqueta;
```

Aparecem **A01 e A02**. A consulta lista todas as cópias da obra, inclusive
a emprestada. Compare com a [consulta de disponibilidade](sql/03-consultas.sql).

- Digite `.demo` para acompanhar uma devolução, uma nova retirada e a reversão.
- Digite `.sair` para encerrar. O banco fica na memória e cada execução começa do zero.

## Consulta rápida

| Tarefa | Comando | Exemplo completo |
| --- | --- | --- |
| Definir a estrutura (DDL) | `CREATE TABLE` | [01 · Estrutura](sql/01-estrutura.sql) |
| Incluir dados (DML) | `INSERT` | [02 · Dados fictícios](sql/02-dados.sql) |
| Ler e combinar tabelas | `SELECT`, `JOIN` | [03 · Consultas](sql/03-consultas.sql) |
| Alterar ou excluir linhas (DML) | `UPDATE`, `DELETE` | [04 · Alterações reversíveis](sql/04-alteracoes.sql) |

Os scripts usam **SQLite**. Para usá-los em outro editor SQLite, abra um
banco vazio e execute os arquivos de 01 a 04, em ordem, na mesma conexão.
O comando `PRAGMA` e o índice parcial do exemplo exigem adaptação para MySQL.

## Outros exemplos

- [Aulas de SQL](BD/) — scripts com sintaxe de MySQL para praticar em outro ambiente.
- [SQLite com Python](import_sqlite3.py) — exemplo que grava os dados no arquivo
  `guerreiros_z.db` da pasta em que você executa o programa. Para praticar sem
  alterar arquivos, use o laboratório em memória com `python3 praticar.py`.
