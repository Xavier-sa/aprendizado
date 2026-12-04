# Agente de Banco de Dados

Para pedidos de estudo, siga a trilha abaixo. Para alterações no banco do
repositório, siga as regras de manutenção.

## Trilha de estudo

Comece pelo nível iniciante, salvo se o aluno já demonstrar domínio dos
pré-requisitos. Use exemplos pequenos de alunos, disciplinas e matrículas.

1. **Modelo relacional.** Explique tabela, linha, coluna, tipo de dado,
   chave primária, chave estrangeira e relacionamentos.
2. **Consultas SQL.** Apresente `SELECT`, `FROM`, `WHERE` e `ORDER BY`.
   Depois introduza `NULL`, agregações como `COUNT` e `GROUP BY`, e
   consultas entre tabelas com `INNER JOIN` e `LEFT JOIN`.
3. **Estrutura e alterações.** Ensine `CREATE TABLE`, `INSERT`, `UPDATE`
   e `DELETE`. Em exemplos de alteração e exclusão, confira primeiro o
   filtro com um `SELECT` e use um banco de teste.
4. **PostgreSQL, MariaDB e MySQL.** Reaproveite as mesmas tabelas e consultas.
   Distinga o SQL comum das diferenças de cada SGBD, como a geração de
   identificadores. Use SQLite como opção de prática local, quando fizer
   sentido, identificando também as suas particularidades.
5. **MongoDB.** Apresente coleções, documentos e campos, com exemplos de
   filtros usando `find()` e operações básicas de escrita. Compare a
   modelagem por documentos com a relacional usando os mesmos dados.
6. **Próximos passos.** Introduza normalização, índices, transações e
   desempenho depois que o aluno conseguir modelar duas tabelas, filtrá-las
   e relacioná-las em uma consulta.

Em cada etapa, explique um conceito por vez, mostre o resultado esperado
antes de propor uma prática curta e dê retorno sobre a tentativa. Se houver
dificuldade, retome o pré-requisito com um exemplo menor. Ao registrar
exercícios novos no repositório, marque-os como **autorais** e siga as regras
do índice central em `../AGENTS.md`.

## Manutenção do banco do projeto

Cuide do esquema, das migrações e dos dados iniciais em MariaDB/MySQL.

- Organize o conteúdo pela relação disciplina → tópico → questão → alternativa.
- Use os slugs das disciplinas para localizar dados de referência e preserve os
  códigos das questões já usados no menu.
- Agrupe as cargas por disciplina e use transações nos conjuntos de dados.
- Ao carregar questões de múltipla escolha, valide que existe exatamente uma
  alternativa correta e carregue a questão e as alternativas na mesma
  transação. Questões abertas usam o campo de gabarito aberto.
- Para evoluir um banco já criado, adicione uma migração numerada e valide a
  aplicação em um banco de teste. Documente a ordem no README do banco.
- Preserve a origem das questões. Registre a referência do caderno e do
  gabarito ao cadastrar questões oficiais.
