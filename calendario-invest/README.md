# WX Meta · Calendário Invest

[Veja o favicon em cinco tamanhos](docs/IMAGENS/validacoes/2026-12-30-favicon/favicon.png).

O WX Meta ajuda você a transformar uma meta financeira distante em pequenos
passos que cabem no seu orçamento. Você escolhe quanto quer guardar, o
calendário sugere uma sequência de valores e cada depósito registrado torna
o progresso visível.

Na `main`, esta página serve como documentação de referência do projeto. A branch
[`calendario-invest`](https://github.com/Xavier-sa/aprendizado/tree/calendario-invest/calendario-invest)
contém o aplicativo Flask, os testes, o tutorial em vídeo e o workflow que
publica as atualizações na Vercel.

## Agente de segurança SQL

O [agente de revisão](docs/AGENTE-SEGURANCA.md) verifica o uso de SQL no aplicativo
e nos scripts. Rode `python -m unittest discover -s tests -p "test_seguranca_sql.py" -v`
para uma revisão local. A suíte do CI executa a regra em cada alteração coberta pelo fluxo.
Veja a [validação com dados fictícios](docs/IMAGENS/validacoes/2026-12-31-seguranca-sql/testes.png).

## Privacidade e dados da conta

Em **Painel → Meus dados**, consulte o perfil e até 20 eventos recentes, corrija o nome
ou exclua uma conta comum com senha e confirmação. O cadastro grava a versão e a data
de ciência do aviso. [Meus dados](docs/IMAGENS/validacoes/2026-12-31-conta/conta-390.png)
e [aviso de privacidade](docs/IMAGENS/validacoes/2026-12-31-aviso/aviso-1280.png).

Na Vercel, configure um segredo exclusivo em `SECRET_KEY` e a conexão Neon em
`DATABASE_URL`. O cliente PostgreSQL precisa de libpq 16+ com raízes de confiança
do sistema. Teste a conexão em homologação. Agende `flask --app app expurgar-acessos`
diariamente com o banco correto. Veja o [plano de privacidade](docs/PRIVACIDADE.md)
para retenção, restauração, incidentes e responsabilidades.

## Aplicação publicada

Abra a [home do WX Meta](https://meta.wasxtech.com.br/) para conhecer o
tutorial e use **Entrar** para acessar sua conta.

No painel, você pode criar e editar metas, organizar os bancos onde guarda
dinheiro e registrar depósitos manualmente. Seus dados ficam separados por
conta. O resumo mostra quanto você guardou, quanto falta e quais etapas foram
concluídas. As transferências acontecem no seu banco.

O acesso ao calendário é gratuito. A [página de apoio](https://meta.wasxtech.com.br/apoio)
mostra a opção de contribuição voluntária quando o Pix está habilitado.

## O que existe na branch do aplicativo

| Área | Funcionalidades |
| --- | --- |
| Acesso e simulação | Cadastro e login com e-mail e senha. Visitantes podem simular uma meta sem conta e entrar para salvar a simulação ou imprimir. |
| Metas e bancos | Criar, selecionar, editar e excluir metas. Cadastrar, renomear e remover bancos respeitando os vínculos com depósitos. |
| Depósitos e progresso | Registrar valor, banco, método e data. Editar ou voltar um depósito para pendente pelo controle de status. Filtrar por situação e acompanhar total, saldo e etapas concluídas. |
| Árvore Financeira e impressão | A árvore acompanha a evolução da meta ativa. A lista de depósitos pode ser impressa ou salva em PDF pelo navegador. |
| Experiência de uso | Temas claro e escuro, controles e modais padronizados, contraste revisado e layout responsivo. Alterações de metas, bancos e depósitos recarregam o painel após confirmação da API. |
| Administração | Gerenciar contas, consultar resumos de metas por usuário e manter um caderno mensal de despesas privado por administrador. |

### Encontrar uma meta

No computador, **Minhas metas** aparece ao lado do calendário. No celular,
toque em **Minhas metas** para abrir a lista. Busque pelo nome ou pela
categoria, mesmo sem acentos, e filtre pela situação.

Até que você atribua a primeira categoria, a lista reúne os objetivos por
situação. Use **Nova meta** ou **Editar meta** para escolher uma categoria.
Os objetivos que ainda não foram classificados ficam em **Sem categoria**.

- [Painel no computador](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/painel-1280.png)
- [Painel no celular](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/painel-390.png)
- [Busca no celular](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/busca-390.png)
- [Agrupamento por situação](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/por-situacao-1280.png)
- [Escolha da categoria](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/categoria-1280.png)
- [Grupos no tema escuro](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/grupos-390-escuro.png)

### Consulta de metas pela administração

Em **Usuários**, procure a conta pelo nome ou e-mail e selecione **Ver metas**.
Administradores ativos podem consultar os valores e o progresso de cada meta
em modo de leitura. Essa tela não mostra bancos nem depósitos individuais e
preserva o calendário selecionado por cada pessoa.

Em **Ver como usuário**, o administrador pode trocar de meta, testar filtros e
abrir formulários em modo de leitura. Os totais são reais. Os bancos recebem
nomes fictícios e a grade marca os primeiros números conforme a contagem
de depósitos. Contas desativadas mostram o bloqueio de acesso.

[Capturas da prévia](docs/IMAGENS/validacoes/2026-12-30-previa/)

- [Busca de usuários](docs/IMAGENS/validacoes/2026-12-21-consulta-admin/usuarios-1280.png)
- [Consulta no computador](docs/IMAGENS/validacoes/2026-12-21-consulta-admin/metas-1280.png)
- [Consulta no celular](docs/IMAGENS/validacoes/2026-12-21-consulta-admin/metas-390.png)

### Caderno de despesas em revisão

Em **Despesas > Carro ou Moto > Licenciamento**, consulte a taxa anual de MS
no prazo (4,53 UFERMS por veículo) e informe o valor em reais do mês. [Capturas do licenciamento](docs/IMAGENS/validacoes/2026-12-30-licenciamento/)

**Despesas pendentes** reúne bancos, cartões e dívidas e mostra o saldo a
pagar dos registros com valor informado. O agrupamento pode ser ajustado
na edição. **Gasolina** está disponível em Carro e Moto, junto a Pneus.

- [Despesas pendentes no celular](docs/IMAGENS/validacoes/2026-12-07-despesas-pendentes/pendentes-390.png)
- [Despesas pendentes no desktop](docs/IMAGENS/validacoes/2026-12-07-despesas-pendentes/pendentes-1280.png)

O caderno agrupa **Lazer e entretenimento**, totaliza os lançamentos e
permite calcular a reserva pelos dias do mês e indicar o banco. A revisão
do CRUD também validou a edição da reserva e a rejeição de IDs inválidos
ou inexistentes na administração de contas.

- [Lazer no celular](docs/IMAGENS/validacoes/2026-12-07-lazer-crud/lazer-390.png)
- [Lazer no desktop](docs/IMAGENS/validacoes/2026-12-07-lazer-crud/lazer-1280.png)

A navegação mensal mostra o mês e o ano de destino nos links de mês
anterior e seguinte. Também permite voltar ao mês atual de São Paulo ou
escolher outro período em um seletor. Os controles usam um componente Jinja.

- [Navegação mensal no celular](docs/IMAGENS/validacoes/2026-12-07-navegacao-mensal/navegacao-390.png)
- [Navegação mensal no desktop](docs/IMAGENS/validacoes/2026-12-07-navegacao-mensal/navegacao-1280.png)

A atualização preparada na branch `calendario-invest` identifica as seções
com fundos suaves, exibe a situação em selos e dá um rótulo explícito à
edição de cada despesa. As capturas usam dados fictícios.

O caderno também permite remover uma despesa apenas do mês exibido, com
confirmação e verificação de acesso à conta. Os demais meses e a recorrência
são preservados. A regra de manutenção exige criação, consulta, edição e
remoção ou arquivamento no backend para novos cadastros.

Ao concluir uma entrega com commit, publique a branch de trabalho e esta
branch de capturas no remoto. Confirme que os dois commits estão no GitHub.

- [Celular, 390 px](docs/IMAGENS/validacoes/2026-12-06-caderno-legibilidade/caderno-390.png)
- [Desktop, 1280 px](docs/IMAGENS/validacoes/2026-12-06-caderno-legibilidade/caderno-1280.png)
| Caderno de despesas | Cadastro de despesas pontuais ou recorrentes, busca, filtros, previsão, pagamentos parciais ou integrais, descontos e saldo por mês. |
| Veículos, imóvel e estudos | Grupos mensais para carro e moto, contas e manutenção do imóvel, e categorias de estudos como IA, faculdade, cursos e pós-graduação. O carnê do imóvel reaproveita o valor previsto e mantém pagamentos e descontos no mês original. |
| Abertura de Natal | Animação na página inicial disponível em dezembro pelo horário de São Paulo. O administrador pode ativar ou desativar em **Usuários → Abertura de Natal**. |
| Operação | Aplicação Flask na Vercel, PostgreSQL Neon em produção e JSON para execução local. A API evita cache de dados privados e reduz a preparação repetida do banco. |

## Alterações recentes documentadas

- [Seção Estudos](https://github.com/Xavier-sa/aprendizado/commit/5ee11cdf)
  adicionou a classificação de despesas de estudo ao caderno administrativo.
- [Caderno e abertura de Natal](https://github.com/Xavier-sa/aprendizado/commit/562ea7c0)
  adicionou os grupos de veículos e imóvel, o carnê mensal e o controle sazonal.
- [Contraste e responsividade](https://github.com/Xavier-sa/aprendizado/commit/4a806a4d)
  corrigiu a leitura dos botões do caderno e registrou a validação em quatro larguras.
- [Modais e confirmação](https://github.com/Xavier-sa/aprendizado/commit/0ca2298c)
  padronizou os formulários e acrescentou confirmação após recarregar o painel.
- [Latência e cache da API](https://github.com/Xavier-sa/aprendizado/commit/e891bd80)
  reduziu comandos repetidos no banco e acrescentou tratamento de requisições pendentes.

As [capturas de validação](https://github.com/Xavier-sa/aprendizado/tree/calendario-invest/calendario-invest/docs/IMAGENS/validacoes)
ficam na branch do aplicativo, organizadas por alteração e feitas com dados fictícios.
Esta página descreve a branch do aplicativo. A versão disponível no domínio
depende do deploy correspondente.

## Fluxo visual

As capturas abaixo mostram um exemplo de ponta a ponta com dados fictícios.
Algumas telas são de uma versão anterior da interface.

### 1. Acesso à conta

![Tela de login do Calendário Invest](docs/VIDEO-TUTORIAL/capturas/01-login.png)

### 2. Cadastro individual

![Criação de conta com dados separados por usuário](docs/VIDEO-TUTORIAL/capturas/02-cadastro.png)

### 3. Painel inicial

![Painel inicial de uma nova conta](docs/VIDEO-TUTORIAL/capturas/03-painel-inicial.png)

### 4. Organização dos bancos

![Cadastro do banco usado na meta](docs/VIDEO-TUTORIAL/capturas/04-banco-cadastrado.png)

### 5. Criação de uma meta real

![Formulário de criação da meta](docs/VIDEO-TUTORIAL/capturas/05-nova-meta.png)

### 6. Objetivo transformado em pequenos passos

![Meta de R$ 3.600 dividida em 85 depósitos](docs/VIDEO-TUTORIAL/capturas/06-meta-transformada-em-passos.png)

### 7. Registro de um depósito

![Registro do primeiro depósito](docs/VIDEO-TUTORIAL/capturas/07-registrar-deposito.png)

### 8. Progresso visível

![Primeiro depósito concluído e resumo atualizado](docs/VIDEO-TUTORIAL/capturas/08-progresso-real.png)

## Tutoriais e documentação

- [Vídeo do tutorial](https://github.com/Xavier-sa/aprendizado/blob/calendario-invest/calendario-invest/video-tutorial/output/wx-meta-tutorial.mp4)
- [Prévia da página de apoio](https://github.com/Xavier-sa/aprendizado/blob/calendario-invest/calendario-invest/docs/IMAGENS/apoio-wx-meta.png)
- [README do aplicativo e instruções de execução](https://github.com/Xavier-sa/aprendizado/blob/calendario-invest/calendario-invest/README.md)
- [Visão do projeto, atores e regras de negócio](https://github.com/Xavier-sa/aprendizado/blob/calendario-invest/calendario-invest/docs/PROJETO.md)
- [Como funciona o acesso público e a simulação](https://github.com/Xavier-sa/aprendizado/blob/calendario-invest/calendario-invest/docs/ACESSO-PUBLICO.md)
- [Como usar o caderno administrativo de despesas](https://github.com/Xavier-sa/aprendizado/blob/calendario-invest/calendario-invest/docs/CADERNO-DESPESAS.md)
