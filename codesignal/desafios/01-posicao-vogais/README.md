# Posições das vogais

Encontre as posições de `a, e, i, o, u`, incluindo maiúsculas. Devolva uma lista
em ordem crescente. Neste desafio, vogais com acento ficam de fora.

## Como resolver

Use `enumerate` para receber o índice e a letra juntos. Em `"lua"`, l ocupa
a posição 0, u ocupa 1 e a ocupa 2. Guarde apenas os índices 1 e 2.
Se não houver vogais, devolva uma lista vazia.

**Custo.** Uma passagem pelo texto de tamanho n, tempo O(n). Para k vogais,
a lista ocupa O(k) de espaço.

**Experimente** `solution("Hello WORLD")` → `[1, 4, 7]`.

[Ver solução](solucao.py) · [Conferir testes](test_solucao.py) · [Voltar à trilha](../../README.md)
