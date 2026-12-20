# Modelagem de dados

## 1. Da pergunta à tabela

Um **banco de dados** é uma coleção organizada de informações. O programa
que cuida de guardar, consultar e proteger esses dados é o **sistema
gerenciador de banco de dados** (SGBD). Aqui usamos SQLite. SQL é a
linguagem que usamos para conversar com ele.

Imagine uma biblioteca. Ana pede **O mapa azul**. Há duas cópias na coleção.
Se anotarmos apenas o título, como saber qual delas saiu?

| id | etiqueta | livro_id |
| --- | --- | --- |
| 1 | A01 | 1 |
| 2 | A02 | 1 |
| 3 | B01 | 2 |

- **Tabela** é o conjunto de registros de um mesmo tipo. Esta se chama `exemplar`.
- **Linha** representa uma ocorrência. A segunda linha descreve a cópia A02.
- **Coluna** descreve uma característica. A coluna `etiqueta` identifica a cópia na estante.
- **Valor** é o conteúdo de uma célula. O valor 1 em `livro_id` aponta para a obra de código 1.

### Modele antes de programar

1. **Conceitual.** Descreva os fatos. Uma pessoa retira uma cópia e depois a devolve.
2. **Lógico.** Separe os dados em tabelas, escolha as chaves e ligue as tabelas.
3. **Físico.** Escreva o SQL do SGBD escolhido, definindo tipos, restrições e índices.

**Teste rápido.** A biblioteca comprou uma terceira cópia de O mapa azul.
Qual tabela recebe uma linha? A tabela `exemplar`. O cadastro do livro já existe.

## 2. Como ler o diagrama

Uma **entidade** é algo que precisamos distinguir, como um leitor. Um
**atributo** descreve essa entidade, como seu nome. O **relacionamento**
expressa uma ligação. Aqui, o empréstimo registra quem retirou qual cópia e quando.

![Diagrama das tabelas livro, exemplar, leitor e emprestimo](diagramas/biblioteca.svg)

Leia cada ligação nos dois sentidos. O número junto à tabela indica quantas
linhas dela podem corresponder a uma linha da outra tabela.

- Um livro pode ter **zero ou muitos** exemplares. Cada exemplar pertence a **um** livro.
- Um leitor pode fazer vários empréstimos. Cada empréstimo tem um único leitor.
- Um exemplar pode aparecer em vários empréstimos ao longo do tempo. Só um deles pode estar aberto.

### Três regras para reconhecer

**PK**, chave primária, identifica cada linha. Dois leitores podem se chamar
Ana e ainda ter códigos diferentes. **FK**, chave estrangeira, aponta para uma
chave em outra tabela. **UQ**, restrição de unicidade, impede etiquetas repetidas.

Se `emprestimo.leitor_id` vale 1, procure `leitor.id = 1` para descobrir o nome.
Recusar um empréstimo para um leitor inexistente é um exemplo de **integridade referencial**.

## 3. Um, muitos ou nenhum?

A **cardinalidade** indica quantas ocorrências podem participar de uma ligação.
Pergunte sempre pelos dois lados. O mínimo zero indica participação opcional.

| Relação | Regra de exemplo | Como representar |
| --- | --- | --- |
| 1:1 | Cada leitor tem no máximo um cartão ativo, exclusivo dele. | Na tabela de cartões ativos, use uma FK obrigatória e única para o leitor. |
| 1:N | Uma gravadora publica vários discos. Cada disco tem uma gravadora. | A FK fica no disco, o lado de muitos. |
| N:N | Um livro pode ter vários autores. Um autor pode escrever vários livros. | Crie uma tabela associativa. |

![Diagrama de autoria com a tabela associativa livro_autor](diagramas/autoria.svg)

A tabela do meio guarda um par por autoria. Os pares (1, 7) e (1, 8)
representam dois autores do mesmo livro. A **chave composta** impede
repetir o mesmo par. Este é um exemplo adicional de modelagem.

A relação entre livro e autor continua **binária**. Um relacionamento
**ternário** associa três participantes num mesmo fato, como um fornecedor
que entrega um produto para uma obra de construção.

### Como evitar repetições

Na biblioteca, guarde o título em `livro` e a etiqueta em `exemplar`.
Se corrigir um título, altere uma linha. Essa separação é parte da **normalização**.
Evite listas como “Ana, Beto” em uma coluna de autores. Use um par por linha.

[Próxima aula · SQL na prática](02-sql.md) · [Início](README.md)
