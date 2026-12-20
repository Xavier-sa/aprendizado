# CodeSignal · Lógica de programação com Python

**O que acontece com o espaço em `"A B"` quando contamos os caracteres?**
Ele conta também. São três caracteres, nas posições 0, 1 e 2.
Use essa ideia para começar a percorrer textos, tomar decisões e construir funções.

[Começar pela primeira aula](fundamentos/00-comparar-nomes/README.md) · [Ir aos desafios](#desafios) · [Rodar os testes](#como-testar)

## Primeira prática

Use Python 3. Os exercícios usam apenas a biblioteca padrão. Abra o terminal
na pasta `codesignal`. No Windows, você pode substituir `python3` por `py`.

1. Leia o [exercício de contagem](fundamentos/01-contar-caracteres/README.md).
2. Preveja o resultado para `"Olá Mundo"`. Conte também o espaço.
3. Execute a solução e compare com sua previsão.

```bash
python3 fundamentos/01-contar-caracteres/solucao.py
```

O resultado é **9**. Agora troque o texto do exemplo por `"A B"` e tente de novo.
O trecho abaixo mostra como acompanhar cada passo do laço.

```python
texto = "A B"
total = 0
for caractere in texto:
    total += 1
    print(repr(caractere), total)
```

| Caractere | Posição no texto | Total depois de contar |
| --- | ---: | ---: |
| `'A'` | 0 | 1 |
| `' '` | 1 | 2 |
| `'B'` | 2 | 3 |

A posição começa em zero. O total indica quantos caracteres já passaram pelo laço.

## Fundamentos

| Aula | O que você pratica |
| --- | --- |
| [00 · Comparar nomes](fundamentos/00-comparar-nomes/README.md) | Entrada pelo teclado, variáveis, igualdade e booleanos |
| [01 · Contar caracteres](fundamentos/01-contar-caracteres/README.md) | Texto, números inteiros e repetição com `for` |
| [02 · Inverter texto](fundamentos/02-inverter-texto/README.md) | Índices, `range` e listas |
| [03 · Remover vogais](fundamentos/03-remover-vogais/README.md) | Condições, acentos e seleção de caracteres |
| [04 · Contar palavras](fundamentos/04-contar-palavras/README.md) | Separadores, `split` e `len` |
| [05 · Substituir caracteres](fundamentos/05-substituir-caracteres/README.md) | Parâmetros e escolha com `if` e `else` |

## Desafios

Tente resolver cada problema antes de abrir a solução. Os enunciados em
português indicam quais recursos evitar para exercitar a lógica manual.

| Desafio | Estratégia |
| --- | --- |
| [01 · Posições das vogais](desafios/01-posicao-vogais/README.md) | Guardar os índices encontrados |
| [02 · Avançar uma letra](desafios/02-avancar-alfabeto/README.md) | Tratar o fim do alfabeto |
| [03 · Alternar maiúsculas e minúsculas](desafios/03-alternar-maiusculas/README.md) | Buscar a letra correspondente |
| [04 · Substituir caracteres](desafios/04-substituir-caracteres/README.md) | Reescrever a solução sem métodos de string |
| [05 · Trocar pares vizinhos](desafios/05-trocar-pares/README.md) | Guardar um caractere até o seguinte chegar |
| [06 · Reconhecer um palíndromo](desafios/06-palindromo/README.md) | Percorrer o texto pelas duas pontas com `while` |

## Como testar

Para conferir toda a trilha, execute na pasta `codesignal`:

```bash
python3 executar_testes.py
```

Para ver cada teste pelo nome, acrescente `-v`. Você também pode usar
`python3 -m unittest discover` nessa pasta. Para testar apenas uma aula, rode
o arquivo correspondente, por exemplo:

```bash
python3 desafios/05-trocar-pares/test_solucao.py
```

**OK** indica que os casos passaram. Se aparecer **FAIL**, procure a linha
com `assertEqual`. O primeiro argumento é o valor calculado e o segundo é
o esperado. Refaça o exemplo no papel antes de alterar a solução.

## Consulta rápida

- **Função** agrupa instruções. Em `def contar_caracteres(texto):`, o parâmetro
  `texto` recebe o valor informado na chamada. `return` devolve o resultado
  para quem chamou. `print` mostra um valor na tela.
- **Lista** guarda itens em ordem. `append` acrescenta um item ao final.
- **Dicionário** associa uma chave a um valor. No palíndromo, letras maiúsculas
  e minúsculas apontam para a mesma forma de comparação.
- **Complexidade** descreve como o trabalho cresce com o tamanho da entrada.
  Visitar cada uma das n letras uma vez com trabalho constante por letra
  custa O(n). Acessar um único índice válido custa O(1).

Nos desafios de construção manual, concatenar strings repetidamente pode
custar O(n²) pelas cópias do texto acumulado. Quando a tarefa permitir,
prefira reunir os caracteres em uma lista e aplicar `join` uma vez.
