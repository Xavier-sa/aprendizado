# Como atualizar sua branch com as mudanças da main

Salve suas alterações em um commit antes de começar. No exemplo, a branch de trabalho se chama `minha-feature`. Substitua esse nome pelo da sua branch.

## Incorporar as mudanças com merge

```bash
git switch minha-feature
git status
git fetch origin
git merge origin/main
```

O comando `fetch` atualiza a referência local à `main` remota. O comando `merge` incorpora essas mudanças à branch atual. A `main` local permanece como estava.

Se o Git indicar conflitos, use `git status` para localizar os arquivos. Abra cada um, escolha o conteúdo final e remova os marcadores de conflito. Para cada arquivo corrigido, execute `git add caminho/do/arquivo`. Conclua com `git merge --continue` ou cancele com `git merge --abort`.

Confira o resultado, execute os testes do projeto e publique a branch quando estiver pronta.

```bash
git status
git push -u origin minha-feature
```

## Quando usar rebase

Se os commits da sua branch ainda são locais, você também pode reaplicá-los sobre a versão atual da `main`. Escolha esta opção como alternativa ao merge.

```bash
git switch minha-feature
git fetch origin
git rebase origin/main
```

Em caso de conflito, corrija os arquivos, adicione cada um com `git add` e execute `git rebase --continue`. Para voltar ao estado inicial, use `git rebase --abort`. O rebase altera o histórico dos commits reaplicados. Em branches compartilhadas, prefira o merge.
