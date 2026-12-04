# Agente de Banco de Dados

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
