# Substituição manual de caracteres

Receba um texto e dois caracteres, c1 e c2. Substitua todas as ocorrências
exatas de c1 por c2. Faça a troca sem chamar funções ou métodos prontos,
inclusive `replace` e `join`.

## Como resolver

Comece com o resultado vazio. Para cada letra, acrescente c2 se ela for
igual a c1. Caso contrário, acrescente a letra original. Em `"ovo"`, ao trocar
o por a, o resultado cresce de `"a"` para `"av"` e então para `"ava"`.

Compare com a [versão que usa uma lista](../../fundamentos/05-substituir-caracteres/solucao.py).

**Experimente** `replace_character("banana", "a", "o")` → `'bonono'`.

[Ver solução](solucao.py) · [Conferir testes](test_solucao.py) · [Voltar à trilha](../../README.md)
