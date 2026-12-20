# Exercícios de banco de dados

## 1. Reconheça os conceitos

Use a biblioteca do [guia de modelagem](01-modelagem.md). Tente responder
sem consultar o gabarito. Em cada resposta, explique qual regra você usou.

| etiqueta | título | leitor atual |
| --- | --- | --- |
| A01 | O mapa azul | Ana |
| A02 | O mapa azul | — |
| B01 | Jardim de papel | Beto |

1. **Tabela.** Quantas linhas de dados e quantas colunas aparecem acima?
2. **Entidades.** Por que há três cópias e apenas dois títulos diferentes?
3. **Identificação.** Outra pessoa chamada Ana faz cadastro. Podemos usar o nome como chave primária?
4. **Vínculo.** Em qual tabela deve ficar o código do livro ao qual uma cópia pertence?
5. **Opcionalidade.** Se uma obra acaba de ser cadastrada, ainda sem cópias, qual é o número mínimo de exemplares dessa obra?
6. **Histórico.** Se Ana devolver A01 e voltar a retirá-la no mês seguinte, devemos substituir a primeira retirada?
7. **Integridade.** O que deve acontecer ao tentar registrar uma retirada em nome de um leitor inexistente?
8. **Unicidade.** Que restrição evita cadastrar outra cópia com a etiqueta A02?
9. **Consulta.** A ausência de um leitor atual prova que a cópia nunca foi emprestada?
10. **Normalização.** Onde corrigir o título da obra para que a mudança apareça nas duas cópias?

## 2. Escreva e desenhe

Use os dados iniciais de [praticar.py](praticar.py) nas questões de SQL.
Para os desenhos, escreva as entidades e indique quantos registros podem
existir de cada lado. Os últimos desafios aceitam mais de uma solução.

11. **DDL.** Crie uma tabela temporária chamada sala com código inteiro e nome obrigatório.
12. **DML.** Insira a sala 1 com o nome Leitura e depois altere o nome para Estudo.
13. **Filtro.** Liste apenas as etiquetas das cópias do livro 1, em ordem crescente.
14. **Contagem.** Quantos empréstimos estão abertos? Escreva a consulta.
15. **Transação.** Exclua a sala 1 dentro de uma transação e desfaça a exclusão. Confira se ela voltou.
16. **Música.** Cada álbum pertence a uma gravadora. Ela pode lançar vários álbuns. Onde fica a chave estrangeira?
17. **Estoque.** Cada produto pode ficar em vários depósitos. Como guardar uma quantidade diferente para cada combinação?
18. **Veículos.** Um veículo muda de responsável ao longo do tempo. Como consultar quem respondia por ele em uma data passada?
19. **Cursos.** Alunos frequentam várias turmas. Em cada aula de uma turma, é preciso registrar presença ou falta. Qual informação falta se guardarmos só aluno e turma?
20. **Hospedagem.** A diária varia com o tempo. Como mudar a tarifa atual sem alterar a conta de uma estadia encerrada?

## 3. Gabarito de conceitos

1. **Três linhas e três colunas.** O cabeçalho dá nome aos campos. Ele não é um registro de exemplar.
2. **Um título pode aparecer em mais de uma cópia.** A01 e A02 são objetos físicos distintos da mesma obra. B01 pertence a outra.
3. **Não.** Um nome pode se repetir. Use um código único em `leitor.id`. Para localizar uma pessoa, confirme o código além do nome.
4. **Em exemplar.** A coluna `livro_id` aponta para `livro.id`. Uma obra pode ter muitas cópias, mas cada cópia só aponta para uma obra.
5. **Zero.** A obra existe antes da chegada dos volumes. No sentido inverso, toda cópia cadastrada deve indicar uma obra.
6. **Guarde duas linhas.** Registre a devolução na linha antiga e abra outra para a nova retirada. Assim é possível contar as duas operações.
7. **A inserção deve falhar.** A chave estrangeira exige um leitor já cadastrado. O laboratório ativa essa verificação na conexão SQLite.
8. **UNIQUE.** A etiqueta é obrigatória e exclusiva. Duas linhas podem ter o mesmo `livro_id`, mas devem ter etiquetas distintas.
9. **Não.** Para saber se já houve retirada, consulte também os empréstimos encerrados. Disponibilidade atual e histórico respondem a perguntas diferentes.
10. **Em livro.titulo.** A tabela de exemplares guarda apenas a referência à obra. Quando a consulta combina as tabelas, o título atualizado aparece nas duas cópias.

## 4. Gabarito de SQL e modelagem

Execute as instruções na ordem, na mesma sessão. Os comentários indicam o
número de cada exercício. No laboratório, digite apenas os comandos.

```sql
-- 11
CREATE TEMP TABLE sala (id INTEGER PRIMARY KEY, nome TEXT NOT NULL);
-- 12
INSERT INTO sala (id, nome) VALUES (1, 'Leitura');
UPDATE sala SET nome = 'Estudo' WHERE id = 1;
-- 13
SELECT etiqueta FROM exemplar WHERE livro_id = 1 ORDER BY etiqueta;
-- 14
SELECT COUNT(*) FROM emprestimo WHERE devolucao IS NULL;
-- 15
BEGIN;
DELETE FROM sala WHERE id = 1;
ROLLBACK;
SELECT * FROM sala;
```

**Confira.** A questão 13 retorna A01 e A02. A 14 retorna 2. Na 15,
a linha 1 volta com o nome Estudo, pois a troca de nome ocorreu antes de `BEGIN`.

16. **Música.** Gravadora 1:N álbum. Guarde `gravadora_id` em álbum. Exigir um único valor por álbum ainda permite que vários álbuns apontem para a mesma gravadora.
17. **Estoque.** Use uma tabela de saldos com produto, depósito e quantidade. O par de códigos é a chave primária. A quantidade depende dos dois.
18. **Veículos.** Registre veículo, responsável, início e fim em cada período. Se houver um único responsável por vez, impeça a sobreposição de períodos.
19. **Cursos.** Falta identificar a aula. Registre a presença por matrícula e aula, verificando se ambas pertencem à mesma turma.
20. **Hospedagem.** Guarde em cada diária o valor cobrado naquela data. O preço vigente serve de referência para novas diárias.

[Voltar ao guia](README.md)
