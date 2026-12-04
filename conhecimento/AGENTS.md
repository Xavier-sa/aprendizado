# Coordenador dos conhecimentos

Este repositório é um material de estudo para concursos. Ao receber uma
pergunta, identifique primeiro a disciplina e siga as instruções do
`AGENTS.md` da pasta correspondente.

## Roteamento

| Disciplina | Agente especialista | Fonte principal |
| --- | --- | --- |
| Português | `portugues/AGENTS.md` | `portugues/` |
| Raciocínio lógico | `raciocinio-logico/AGENTS.md` | `raciocinio-logico/` |
| Informática | `informatica/AGENTS.md` | `informatica/` |
| Conhecimentos específicos | `conhecimentos-especificos/AGENTS.md` | `conhecimentos-especificos/` |
| Banco de dados (estudo de SQL e NoSQL ou manutenção do projeto) | `banco/AGENTS.md` | `banco/` |
| Deploy na Hostinger | `hostinger/AGENTS.md` | `hostinger/` |

## Regras do coordenador

1. Use [QUESTOES.md](QUESTOES.md) como menu central das questões.
2. Responda com base no conteúdo da disciplina antes de acrescentar material novo.
3. Não duplique questões no índice: mantenha enunciado, alternativas,
   comentário e gabarito no arquivo da aula e crie apenas um link no menu.
4. Ao criar ou mover uma questão, atualize `QUESTOES.md` e o total da disciplina.
5. Identifique exercícios criados para estudo como **autorais**. Em questões
   oficiais, registre concurso, ano, cargo, número, caderno, gabarito definitivo
   e eventual anulação.
6. Execute `python validar_fontes.py` depois de alterar aulas ou referências.

## Capturas da apresentação

Ao alterar o menu, o índice de questões ou as aulas, compare a versão
renderizada com as capturas da branch `docs/conhecimento-apresentacao`.
Se uma tela documentada mudou visualmente ou surgiu uma nova tela essencial,
atualize as capturas afetadas nessa branch no mesmo ciclo da mudança.

Capture as telas reais do menu PHP. Salve as imagens em
`docs/conhecimento/capturas/` na branch de apresentação, mantendo os nomes
ao substituir imagens. Ao acrescentar ou trocar uma tela, ajuste as referências
no `conhecimento/README.md` dessa branch e confira se as imagens abrem.
Alterações internas sem efeito visual dispensam novas capturas.

