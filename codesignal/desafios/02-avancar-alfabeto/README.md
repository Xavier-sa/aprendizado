# Avançar uma letra no alfabeto

Substitua cada letra de A a Z pela próxima, preservando a caixa. Depois de Z
vem A. Conserve os demais caracteres. Resolva sem métodos de string.

## Como resolver

Trate z e Z antes dos demais casos. Para as outras letras do alfabeto inglês,
`ord("a")` fornece 97 e `chr(98)` fornece b. Se você somar um diretamente
ao código de z, vai obter um sinal em vez de a.

**Pratique.** Faça o percurso de `"Yz!"` à mão. O resultado é `"Za!"`.

**Experimente** `solution("zZ-9")` → `'aA-9'`.

[Ver solução](solucao.py) · [Conferir testes](test_solucao.py) · [Voltar à trilha](../../README.md)
