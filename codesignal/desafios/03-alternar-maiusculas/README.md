# Alternar maiúsculas e minúsculas

Troque maiúsculas por minúsculas e vice-versa entre A e Z. Preserve números,
espaços, pontuação e letras fora desse intervalo. Nesta prática, não use
funções prontas nem métodos como `lower`, `upper`, `swapcase` ou `join`.

## Como resolver

Uma dupla como `"aA"` representa as duas versões da letra. Procure uma
dupla que contenha o caractere atual e escolha o outro membro. O comando
`break` interrompe a busca assim que há correspondência.

**Teste mental.** Para `"aB3"`, as trocas dão A e b. O 3 permanece intacto.

**Experimente** `solution("HelLo WoRld 123")` → `'hELlO wOrLD 123'`.

[Ver solução](solucao.py) · [Conferir testes](test_solucao.py) · [Voltar à trilha](../../README.md)
