# Aprenda Python pelo terminal

Pratique nove conceitos, de variáveis a funções. Cada aula mostra um exemplo
curto e faz uma pergunta. O programa registra seus acertos e erros para a
próxima revisão.

## Primeira sessão

Na raiz do repositório, execute com Python 3.8 ou superior. No Windows,
substitua `python3` por `py`. O programa usa apenas a biblioteca padrão.

```bash
python3 LINGUAGENS/PYTHON/sistema-aprendizado/main.py
```

1. Escolha **1** para estudar. Leia o exemplo e digite **A** ou **B**.
   Se errar, veja o gabarito e volte à opção 1 para retomar a aula.
2. Escolha **2** para resolver desafios numéricos. Digite **dica** para
   ver o código sem gastar uma das três tentativas.
3. Use **7** para revisar os últimos erros e **8** para sair.

| Opção | Para que serve |
| --- | --- |
| 3 | Consultar os conceitos concluídos e a pontuação |
| 4 | Fazer o teste de nível com quatro perguntas |
| 5 | Salvar manualmente o progresso |
| 6 | Reler todos os exemplos sem responder a perguntas |

## Como avançar

Cada conceito rende dez vezes a dificuldade na primeira conclusão. Depois
de concluir todos, use a opção 1 para revisar sem ganhar esses pontos outra vez.
Cada acerto nos desafios vale 25 pontos, inclusive em novas tentativas.

Para fazer o teste, acumule 50 pontos por nível atual. No nível 1, são
50 pontos. No nível 2, são 100. Acerte pelo menos três das quatro questões
para avançar. Há três desafios, liberados nos níveis 1, 2 e 3.

## Onde ficam os dados

O [arquivo de conceitos](conceitos.csv) contém exemplos, explicações e
gabaritos. Para acrescentar uma aula, use um nome único, dificuldade de 1 a 4,
duas alternativas distintas e gabarito A ou B. Mantenha os nomes das aulas
já concluídas para que o programa reconheça seu progresso.

O programa salva `historico.json` e `progresso.json` ao lado de `main.py`,
mesmo quando iniciado em outra pasta. O Git ignora esses arquivos locais.
Para continuar em outro computador, copie os dois arquivos com o programa fechado.

## Para praticar mais

- [Como passar uma função como argumento](../APRENDER_PYTHON/Dia_15/funcoes_como_argumentos.py)
- [Exercícios de lógica com testes automatizados](../../../codesignal/README.md)

Para verificar o programa, execute `python3 test_sistema.py` nesta pasta.
Os testes usam dados temporários.
