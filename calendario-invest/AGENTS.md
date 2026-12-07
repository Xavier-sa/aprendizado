# Instruções para agentes

## Objetivo

Preserve o Calendário Invest como um aplicativo Flask simples para planejar
e acompanhar depósitos sequenciais associados a uma meta financeira.

## Agentes por área

Consulte [docs/AGENTES.md](docs/AGENTES.md) para escolher o papel, delimitar o
escopo e verificar a entrega. Quando o usuário pedir delegação, envie ao
agente as instruções do papel e os arquivos sob sua responsabilidade.

## Tecnologias e arquitetura

- Use Python e Flask no backend.
- Mantenha o frontend em HTML, CSS e JavaScript sem framework.
- Use PostgreSQL Neon em produção e preserve `depositos.json` como fallback
  local. Use dados fictícios nos arquivos versionados.
- Mantenha as regras de negócio e as rotas em `app.py`, a marcação em
  `templates/` e os recursos do navegador em `static/`.
- Consulte `docs/ARQUITETURA.md` antes de alterar o formato dos dados ou a
  fórmula da quantidade de depósitos.

## Padrões de código

- Escreva nomes e mensagens de interface em português.
- Use funções pequenas e mantenha a validação também no backend.
- Preserve a escrita atômica de `depositos.json`.
- Não duplique no JavaScript valores que a API pode fornecer.
- Mantenha a interface responsiva e navegável por teclado.

## Comandos

Instale as dependências:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Execute o aplicativo:

```bash
.venv/bin/python app.py
```

Execute a validação:

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m py_compile app.py
node --check static/app.js
```

## Regras para alterações

- Ao criar um cadastro, cubra criação, consulta, edição e remoção ou
  arquivamento no backend. Preserve autorização, histórico e vínculos.
  Exponha os controles na interface conforme o fluxo de uso.

- Não versione `.venv/`, caches, logs ou arquivos temporários.
- Não apague `depositos.json` nem registros reais durante testes.
- Use um arquivo temporário nos testes que exercitem persistência.
- Não adicione credenciais, tokens, chaves ou dados bancários reais.
- Atualize o README e a documentação quando o comportamento mudar.
- Em toda alteração feita em qualquer branch, atualize o `README.md` com um
  resumo do que mudou e mantenha a branch `docs/calendario-invest-capturas`
  sincronizada com a `main`, para que a documentação e as capturas reflitam
  sempre o estado atual do projeto.
- Ao concluir uma entrega com commit, envie ao remoto os commits da branch
  de trabalho e de `docs/calendario-invest-capturas`. Confira que as duas
  branches remotas apontam para os commits publicados. Se o push falhar,
  registre a falha e indique qual branch ficou pendente.
- Não altere outros projetos do repositório `aprendizado`.

## Validação antes do commit

- Para cada alteração solicitada, gere uma captura que mostre o resultado.
  Para mudanças visuais, capture a tela atualizada. Para mudanças internas,
  capture a verificação relevante, como a saída dos testes ou do CI.
  Use dados fictícios e exclua credenciais, códigos de pagamento reais e
  dados pessoais do enquadramento. Guarde as capturas finais em
  `docs/IMAGENS/validacoes/AAAA-MM-DD-descricao/`, com nomes que identifiquem
  a tela e, quando relevante, a largura e o tema. Use uma pasta distinta
  para cada alteração e indique o caminho da captura na entrega.

1. Execute os testes e as verificações de sintaxe.
2. Confira `git diff --check`.
3. Revise `git status --short` para evitar arquivos gerados e segredos.
4. Confirme que os links e as imagens do README existem.
5. Encerre qualquer servidor local usado na validação.

