# SQL na prática

## 4. DDL cria a estrutura

**DDL** significa linguagem de definição de dados. Pense na ficha em branco.
Quais campos ela terá? Que valores são obrigatórios? O comando abaixo cria
uma versão simplificada da tabela de leitores.

```sql
CREATE TABLE leitor (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL
);
```

- `INTEGER` guarda um número inteiro. `TEXT` guarda texto.
- `PRIMARY KEY` identifica a linha. `NOT NULL` exige um valor.
- `UNIQUE` rejeita repetições. `CHECK` testa uma regra, como impedir uma devolução anterior à retirada.
- `REFERENCES leitor(id)` liga uma coluna à chave da tabela de leitores.

### Um exemplo isolado

No laboratório, a tabela leitor já existe. Para experimentar DDL, digite estes
comandos, um por vez, usando uma tabela temporária de treino.

```sql
CREATE TEMP TABLE treino (id INTEGER PRIMARY KEY);
ALTER TABLE treino ADD COLUMN nome TEXT;
DROP TABLE treino;
```

**CREATE** cria, **ALTER** muda a estrutura e **DROP** remove a tabela
inteira com seus dados. Use o nome `treino` neste exemplo.

### Regra da biblioteca

No [script de estrutura](sql/01-estrutura.sql), um índice único parcial verifica
apenas as linhas em que `devolucao IS NULL`. Assim, A01 pode ter várias
retiradas antigas, mas só uma em aberto. No SQLite, ative as chaves estrangeiras
com `PRAGMA foreign_keys = ON` antes de iniciar a transação.

## 5. DML altera os dados

**DML** significa linguagem de manipulação de dados. Com a ficha pronta,
você pode incluir, alterar e excluir registros. No [laboratório](README.md),
digite os comandos abaixo, um por linha.

```sql
BEGIN;
INSERT INTO leitor (id, nome) VALUES (90, 'Lia');
SELECT * FROM leitor WHERE id = 90;
UPDATE leitor SET nome = 'Lia Reis' WHERE id = 90;
SELECT * FROM leitor WHERE id = 90;
DELETE FROM leitor WHERE id = 90;
SELECT * FROM leitor WHERE id = 90;
ROLLBACK;
```

| Comando | O que observar |
| --- | --- |
| INSERT | Surge a linha de código 90 com o nome Lia. |
| UPDATE | O nome muda para Lia Reis. O código permanece. |
| DELETE | A consulta deixa de encontrar a linha. A tabela continua existindo. |

**Antes de alterar ou excluir**, rode um `SELECT` com o mesmo `WHERE` e
confira as linhas. Sem o filtro, um `UPDATE` ou `DELETE` pode atingir a tabela inteira.

### Confirmar ou desfazer

Uma **transação** agrupa operações. `BEGIN` inicia, `COMMIT` confirma e
`ROLLBACK` desfaz as mudanças ainda não confirmadas. Mesmo com `COMMIT`,
o banco em memória desaparece quando o programa termina.

Digite `.demo` no laboratório recém-aberto. Procure o empréstimo 4
antes e depois de `ROLLBACK`. Ele desaparece, e a retirada 2 volta a
ficar sem data de devolução.

## 6. SELECT responde a perguntas

**Quem está com cada cópia?** O comando `SELECT` consulta dados.
Alguns materiais chamam essa parte de DQL, linguagem de consulta de dados.

```sql
SELECT l.nome, e.etiqueta
FROM emprestimo AS p
JOIN leitor AS l ON l.id = p.leitor_id
JOIN exemplar AS e ON e.id = p.exemplar_id
WHERE p.devolucao IS NULL
ORDER BY e.etiqueta;
```

Você pode colar a consulta em várias linhas. O ponto e vírgula final indica
que o comando está completo.

| nome | etiqueta |
| --- | --- |
| Ana | A01 |
| Beto | B01 |

1. `FROM` indica a tabela de partida. `AS p` dá a ela um apelido curto.
2. `JOIN` combina as linhas que satisfazem a condição escrita depois de `ON`.
3. `WHERE` filtra. Aqui, `NULL` representa uma devolução que ainda não ocorreu. Use `IS NULL`.
4. `SELECT` escolhe as colunas exibidas. `ORDER BY` organiza o resultado.

### Como incluir quem nunca retirou um livro?

Na [terceira consulta](sql/03-consultas.sql), o `LEFT JOIN` preserva todos os leitores.
O `GROUP BY` reúne as linhas por pessoa. `COUNT(p.id)` conta os empréstimos
encontrados e ignora valores nulos. Cris aparece com zero. Com `COUNT(*)`,
a linha de Cris entraria na contagem.

**Resposta ao desafio inicial.** Na quarta consulta, `NOT EXISTS` seleciona
cada cópia sem retirada em aberto. Sobra A02, disponível para outro leitor.

[Praticar com exercícios](exercicios.md) · [Início](README.md)
