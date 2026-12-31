# Agente de segurança SQL

Use este papel ao alterar rotas, acesso ao banco, permissões ou scripts do Calendário Invest.
Revise o diff antes da entrega. Trabalhe com dados fictícios e conexões simuladas.

## Revisão de código

1. Localize as chamadas ao PostgreSQL em `app.py` e `scripts/`. Use uma instrução literal completa por operação. Passe valores pelo segundo argumento do psycopg, com marcadores `%s`. Para documentos JSON, use `Jsonb`. Escolha entre consultas fixas quando o fluxo precisar de variantes.
2. Confira que cada operação lê o usuário da sessão. Para acesso administrativo, valide o administrador ativo, confira o alvo e registre a ação. Teste duas contas fictícias e confira o dono dos registros alterados.
3. Valide formato, comprimento, tipo, intervalos e valores finitos antes de persistir. Preserve os tokens de formulário e o escape do Jinja. Insira textos fornecidos pelo usuário com `textContent`.
4. Confira se mensagens públicas e logs omitem consultas, parâmetros, credenciais e exceções internas. Registre apenas a operação e o resultado da verificação. Trate achados sensíveis pelo canal privado do projeto.
5. Ao criar um diretório de código de produção, inclua-o na descoberta em `tests/test_seguranca_sql.py`. Verifique manualmente outros caminhos de acesso ao banco, inclusive bibliotecas ou funções auxiliares.

## Verificação automática

A partir de `calendario-invest/` execute:

```sh
python -m unittest discover -s tests -p "test_seguranca_sql.py" -v
python -m unittest discover -s tests -v
```

A primeira verificação analisa a sintaxe das chamadas conhecidas na raiz do aplicativo e em `scripts/`. Rejeita texto calculado, marcadores posicionais sem parâmetros e divergências em tuplas ou listas literais de `execute`. O segundo comando inclui os testes Flask de autorização, requisições entre sites, formatos de entrada e respostas de erro. O CI já descobre os dois grupos.

A regra cobre o padrão de uso do psycopg deste projeto. A revisão humana deve conferir autorização, funções SQL no servidor, privilégios e operações indiretas. Registre escopo, testes, resultado e pendências. Em caso de incidente, siga o [plano de privacidade](PRIVACIDADE.md).
