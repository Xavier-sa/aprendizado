# Reconhecer um palíndromo

Um palíndromo tem a mesma sequência de letras nos dois sentidos. Ignore
maiúsculas, espaços, números e pontuação. Resolva sem métodos de string,
sem `reversed` e sem criar uma cópia invertida.

## Como resolver

Use dois índices, um em cada ponta. Pule os caracteres que não pertencem
ao alfabeto da atividade. Compare as letras restantes. Se alguma dupla
diferir, devolva `False`. Se os índices se encontrarem ou se cruzarem,
devolva `True`. Seguindo os testes originais, isso inclui textos sem letras.

**Escopo.** O dicionário associa as letras de A a Z e as acentuadas do
português, incluindo ç, às respectivas minúsculas. Use acentos já combinados
com a letra. Á e á equivalem entre si, mas á e a são diferentes. Outros
alfabetos ficam fora desta versão didática.

**Custo.** Os índices avançam sem voltar. O tempo é O(n) e o espaço auxiliar
é O(1), pois o tamanho do alfabeto é fixo.

**Experimente** `solution("A sacada da casa.")` → `True`.

[Ver solução](solucao.py) · [Conferir testes](test_solucao.py) · [Voltar à trilha](../../README.md)
