# Remover vogais

Retire as vogais maiúsculas e minúsculas do português. Mantenha consoantes,
espaços e sinais. Uma **condição** decide o destino de cada letra.
Se ela não estiver na lista de vogais, guarde-a.

**Faça à mão.** Em `"ação"`, retire a, ã e o. Sobra ç.
A normalização NFC permite reconhecer também uma vogal digitada com o acento separado.

**Experimente** `remover_vogais("Olá Mundo")` → `'l Mnd'`.

[Ver solução](solucao.py) · [Conferir testes](test_solucao.py) · [Voltar à trilha](../../README.md)
