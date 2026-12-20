# Trocar pares vizinhos

Troque o primeiro caractere pelo segundo, o terceiro pelo quarto e assim
por diante. Se o último ficar sozinho, mantenha-o. Não use funções prontas
nem métodos como `reverse` ou `join`.

## Como resolver

Guarde a primeira letra de cada par. Quando a segunda chegar, escreva a
segunda e depois a primeira. Limpe a pendência antes de iniciar outro par.

| Entrada lida | Pendente | Resultado parcial |
| --- | --- | --- |
| a | a | vazio |
| b | vazio | ba |
| c | c | ba |
| d | vazio | badc |
| e | e | badc |

Ao terminar, acrescente o e que ficou pendente.

**Experimente** `solution("abcde")` → `'badce'`.

[Ver solução](solucao.py) · [Conferir testes](test_solucao.py) · [Voltar à trilha](../../README.md)
