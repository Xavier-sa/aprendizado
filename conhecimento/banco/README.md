# Banco de dados

O esquema inicial foi preparado para MariaDB/MySQL com InnoDB e UTF-8.
No cliente SQL do XAMPP, execute na ordem, com os caminhos relativos à raiz
deste projeto:

```sql
SOURCE banco/001-estrutura.sql;
SOURCE banco/002-dados-iniciais.sql;
```

O primeiro arquivo cria o banco `conhecimento` e as tabelas. O segundo
cadastra as quatro disciplinas e os cinco tópicos já presentes no menu.
A carga usa slugs para identificar registros e pode ser executada novamente.

Cada questão pertence a um tópico, que por sua vez pertence a uma disciplina.
As alternativas de múltipla escolha ficam em uma tabela própria. O esquema
impede duas alternativas corretas para a mesma questão. A futura carga ou
aplicação deverá exigir pelo menos uma correta ao cadastrar questões objetivas.

Nesta etapa, o menu PHP continua consultando as aulas em Markdown. As
questões serão importadas para o banco quando a leitura pelo PHP for integrada.
