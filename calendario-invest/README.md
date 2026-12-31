# Calendário Invest

O [ícone do projeto](static/favicon.svg) usa uma seta de crescimento sobre fundo verde nas abas, no login e no painel.

Aplicativo web para transformar uma meta financeira em uma sequência visual
de depósitos. A pessoa define o objetivo, e o sistema calcula a menor tabela
sequencial cuja soma alcança ou ultrapassa o valor informado.

## Funcionalidades

- Cria, seleciona, edita e remove várias metas financeiras.
- Agrupa as metas por categoria ou andamento, com busca e filtros combinados.
- Permite ao administrador consultar o resumo das metas de cada conta em modo de leitura.
- Cria contas com e-mail e senha e separa os dados por usuário.
- Permite explorar o calendário sem conta; criar conta é opcional para salvar metas.
- Mantém uma lista privada de despesas para cada conta administradora, com
  valores pendentes editáveis e controle de quitação.
- Cadastra os bancos usados nos depósitos.
- Calcula automaticamente a quantidade de depósitos necessários.
- Registra, edita e remove depósitos separados por meta e banco.
- Exibe o total depositado, o valor restante e o progresso.
- Filtra os itens entre todos, pendentes e concluídos.
- Alterna entre temas claro e escuro.
- Abre a página de apoio pelo ícone de coração ao lado do nome do aplicativo.
  As doações via Pix ainda não estão disponíveis.
- Salva os dados localmente em JSON com substituição atômica.

## Capturas da aplicação

### Visualização desktop

![Lista de metas e calendário da meta selecionada](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/painel-1280.png)

### Visualização mobile

![Busca por categoria no celular](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/busca-390.png)

## Tecnologias

- Python 3.11 ou superior
- Flask 3
- HTML5
- CSS3
- JavaScript sem framework
- JSON para persistência local
- PostgreSQL Neon para persistência na Vercel

Em deploys na Vercel, a aplicação usa PostgreSQL Neon por meio de
`DATABASE_URL`. Sem essa variável, a execução local continua usando o arquivo
JSON. Consulte [PROJETO.md](docs/PROJETO.md) para conhecer propósito, atores,
regras, arquitetura e operação.

## Estrutura

```text
calendario-invest/
├── app.py                 # Aplicativo Flask e API HTTP
├── depositos.json         # Persistência local e semente inicial
├── requirements.txt       # Dependências Python
├── static/
│   ├── app.js             # Interações da interface
│   └── style.css          # Estilos responsivos
├── templates/
│   └── index.html         # Página principal
├── tests/
│   └── test_app.py        # Testes da API e dos cálculos
├── docs/
│   ├── ARQUITETURA.md
│   ├── PROJETO.md
│   ├── PASSOS.md
│   └── IMAGENS/
└── AGENTS.md
```

## Instalação

1. Entre no diretório do projeto.
2. Crie um ambiente virtual.
3. Instale as dependências.

```bash
cd calendario-invest
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

No Windows, use `.venv\Scripts\python.exe` no lugar de `.venv/bin/python`.

Em telas de até 640 px, os atalhos administrativos usam ícones de acesso
rápido com 36 px. No desktop, os atalhos exibem ícone e texto.

## Execução local

Inicie o servidor:

```bash
.venv/bin/python app.py
```

Acesse `http://127.0.0.1:5000` no navegador. Encerre o servidor com
`Ctrl+C`.

## Como usar

O cadastro permite ler os Termos de uso e o aviso de Privacidade e LGPD em
modais, com caixas separadas para o aceite dos Termos e a ciência do aviso.
O aceite dos Termos é registrado com a versão e a data. Os documentos
continuam acessíveis no login e no painel.

Em **Painel → Meus dados**, consulte o perfil e até 20 eventos recentes, corrija o nome
ou exclua uma conta comum com senha e confirmação. O cadastro grava a versão e a data
de ciência do aviso. [Meus dados](docs/IMAGENS/validacoes/2026-12-31-conta/conta-390.png)
e [aviso de privacidade](docs/IMAGENS/validacoes/2026-12-31-aviso/aviso-1280.png).

Na Vercel, configure um segredo exclusivo em `SECRET_KEY` e a conexão Neon em
`DATABASE_URL`. A aplicação usa os certificados do Certifi para validar o certificado
e o nome do servidor Neon. Teste a conexão em homologação. Agende `flask --app app expurgar-acessos`
diariamente com o banco correto. Veja o [plano de privacidade](docs/PRIVACIDADE.md)
para retenção, restauração, incidentes e responsabilidades.

Na página inicial, escolha **Claro** ou **Escuro** no controle **Tema**. A preferência
fica salva neste navegador e também é aplicada no cadastro, no login, nos
documentos legais, na simulação, no painel e na página de apoio.

Em dezembro, administradores podem ligar ou desligar a abertura de Natal em
**Usuários → Abertura de Natal**. Ela aparece na página inicial, uma vez por
sessão do navegador. Começa desativada e a configuração é compartilhada entre
instâncias pelo PostgreSQL. A abertura e seus recursos são liberados em dezembro
pelo horário de São Paulo.

Na página inicial, selecione **Experimentar sem conta**. Na tela de login,
use **Entrar sem conta** para abrir a mesma simulação sem criar uma conta.
Edite a meta de exemplo e toque nos valores para simular depósitos. A simulação
fica na aba atual. Entre ou crie uma conta quando quiser salvar a meta ou usar
o botão de impressão. Consulte o [fluxo de acesso público](docs/ACESSO-PUBLICO.md).

### Encontrar e classificar metas

No computador, **Minhas metas** fica à esquerda dos depósitos. No celular,
toque em **Minhas metas** para abrir a lista. Digite parte do nome ou da
categoria, com ou sem acentos. Combine a busca com o filtro de situação
e selecione um resultado para abrir seu calendário. **Limpar filtros**
volta a mostrar a lista inteira.

Em **Nova meta** ou **Editar meta**, escolha uma categoria como **Estudos**,
**Veículos** ou **Viagens**. Enquanto nenhuma meta tiver categoria, a lista
agrupa os objetivos por situação. Depois da primeira classificação, os demais
aparecem em **Sem categoria**. Metas antigas podem ser classificadas já na
primeira edição, preservando os depósitos.

Veja o [agrupamento por situação](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/por-situacao-1280.png),
o [campo de categoria](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/categoria-1280.png),
o [painel no celular](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/painel-390.png)
e os [grupos no tema escuro](docs/IMAGENS/validacoes/2026-12-21-metas-organizadas/grupos-390-escuro.png).

### Consultar metas como administrador

Ao abrir `/admin/usuarios` ou `/admin/despesas` sem sessão, entre com a conta
administradora em `/entrar`. Após o login, o sistema retorna à seção solicitada
e verifica se a conta está ativa e tem o papel de administrador.

Em **Usuários**, busque a pessoa pelo nome ou e-mail e selecione **Ver metas**.
A consulta mostra nome, categoria, situação, objetivo, total guardado, saldo
restante e contagem de depósitos. O administrador não pode editar as metas
nessa tela nem consultar os bancos ou os lançamentos individuais. A consulta
preserva a meta ativa de ambas as contas.

Em **Ver como usuário**, o administrador pode trocar de meta, testar filtros e
abrir formulários em modo de leitura. Os totais são reais. Os bancos recebem
nomes fictícios e a grade marca os primeiros números conforme a contagem
de depósitos. Contas desativadas mostram o bloqueio de acesso.

[Capturas da prévia](docs/IMAGENS/validacoes/2026-12-30-previa/)

Veja a [busca de usuários](docs/IMAGENS/validacoes/2026-12-21-consulta-admin/usuarios-1280.png)
e a consulta no [computador](docs/IMAGENS/validacoes/2026-12-21-consulta-admin/metas-1280.png)
e no [celular](docs/IMAGENS/validacoes/2026-12-21-consulta-admin/metas-390.png).

### Caderno de despesas

Em **Despesas > Carro ou Moto > Licenciamento**, consulte a taxa anual de MS
no prazo (4,53 UFERMS por veículo) e informe o valor em reais do mês. [Capturas do licenciamento](docs/IMAGENS/validacoes/2026-12-30-licenciamento/)

Na conta administradora, abra **Despesas** para acessar o caderno mensal.
As seções de veículos, imóvel e estudos têm fundos próprios. Cada despesa
mostra a situação em um selo e oferece o controle **Editar** na própria linha.
Veja a validação em [celular e desktop](docs/IMAGENS/validacoes/2026-12-06-caderno-legibilidade/).
Use **Remover deste mês**, dentro de uma despesa, para retirá-la do caderno
do mês exibido. A ação pede confirmação e preserva os demais meses e a
recorrência.
Use **Mês anterior** e **Mês seguinte** para navegar. Os links mostram o mês
e o ano de destino. Use **Voltar ao mês atual** ou escolha outro mês no
seletor. O mês atual segue o horário de São Paulo.
Veja a [navegação no celular](docs/IMAGENS/validacoes/2026-12-07-navegacao-mensal/navegacao-390.png)
e no [desktop](docs/IMAGENS/validacoes/2026-12-07-navegacao-mensal/navegacao-1280.png).
Busque pelo nome e abra uma linha para editar
ou registrar o total pago no mês. Veja a evolução e as capturas em
[Caderno de despesas](docs/CADERNO-DESPESAS.md).

Em **Despesas fixas de veículos**, abra **Carro** ou **Moto** para registrar
IPVA, licenciamento, gasolina, pneus, óleo, peças, remendo e outros gastos. As categorias
aparecem todos os meses. Os valores e pagamentos ficam no mês em que foram
lançados e entram no resumo do caderno.

Em **Despesas do imóvel**, as contas e os gastos de manutenção seguem
o mesmo registro mensal. Use **Outros** e a observação para gastos que
não se encaixam nas categorias disponíveis.
Contas de água, luz, internet e gás cadastradas no formato anterior aparecem
na seção do imóvel com os lançamentos mensais preservados. O filtro **Pagas**,
no fim da lista, inclui todas as seções do caderno.
O **Carnê mensal da casa** vence no dia 10. A partir do primeiro lançamento,
o valor previsto é reaproveitado nos meses seguintes. Pagamentos e descontos
ficam no mês em que foram registrados.

Em **Estudos**, cadastre despesas de IA, faculdade, cursos, pós-graduação
e materiais. Também é possível mover uma despesa geral para essa seção
selecionando uma categoria de estudos ao editar.

Em **Lazer e entretenimento**, o caderno mostra o total previsto da
categoria. Para um gasto diário, informe a reserva por dia e o banco da
reserva. O valor previsto usa todos os dias do mês selecionado. O banco
é uma indicação de onde guardar o dinheiro.

Em **Despesas pendentes**, consulte bancos, cartões e dívidas e veja o saldo
a pagar dos lançamentos com valor informado. Nomes conhecidos são agrupados
automaticamente. Ao editar, você pode incluir ou tirar um lançamento da seção.
[Veja as capturas em celular e desktop](docs/IMAGENS/validacoes/2026-12-07-despesas-pendentes/).
[Capturas em celular e desktop](docs/IMAGENS/validacoes/2026-12-07-lazer-crud/).
Na administração de contas, operações sobre IDs inválidos ou inexistentes
retornam HTTP 404.

### Acompanhar a meta ativa

A **Árvore Financeira** acompanha a meta ativa. Abra o modal pelo botão ao lado
de **Editar meta**. Cada posição de depósito
registrada ganha uma folha. O valor guardado determina o crescimento e as etapas
da semente aos frutos dourados. A árvore se recompõe a partir dos registros da
meta quando você recarrega o painel, edita ou remove um depósito.

Na seção **Depósitos**, clique em **Imprimir lista** para imprimir a lista
completa da meta ativa em A4 paisagem ou salvá-la como PDF pelo navegador.
De 121 a 288 depósitos, a impressão usa uma grade compacta para caber em uma
folha. Listas maiores podem ocupar mais páginas.

Consulte a [revisão operacional](docs/REVISAO-OPERACIONAL.md), a
[licença](LICENSE.md) e o [guia de contribuição](CONTRIBUTING.md).

A página inicial inclui oito capturas clicáveis. Cada etapa abre uma imagem
ampliada com instruções e navegação. Selecione **Entrar** para acessar sua conta.

1. Selecione **Bancos** e cadastre pelo menos um banco.
2. Use **Nova meta** para criar um objetivo ou edite a meta inicial.
3. Em **Minhas metas**, selecione a meta que deseja acompanhar.
4. Selecione um valor da tabela para registrar o depósito.
5. Escolha o banco, informe o método e a data, e selecione
   **Salvar depósito**.

Os cartões concluídos ficam em cinza e exibem um pequeno **X**. Selecione
novamente o cartão para editar o depósito. Para voltar a deixá-lo pendente,
desative **Registrar como concluído** e selecione **Marcar como pendente**.
Nas alterações de depósitos, metas e bancos, o painel recarrega e mostra uma
confirmação após o servidor salvar a ação.

Os modais de depósitos, metas, bancos e simulação ficam em
`templates/componentes/`. Nas ações de cada modal, use `primary` para a
ação principal, `secondary` para ações de apoio e `danger` para exclusão.

Para uma meta de R$ 23.450,00, a aplicação cria 217 posições. A soma de
1 até 216 é R$ 23.436,00, portanto a posição 217 é necessária para que
a tabela nunca fique abaixo da meta.

## Manutenção da documentação

O [guia de agentes](docs/AGENTES.md#checklist-de-redes-e-conectividade)
inclui o papel de Redes e conectividade e um checklist de revisão para
domínio, HTTPS, conexão com o Neon e incidentes de rede.

Toda alteração feita em qualquer branch deve ser resumida neste `README.md`.
A branch `docs/calendario-invest-capturas` deve permanecer sincronizada com a
`main`, garantindo que a documentação e as capturas representem o estado atual
do projeto.
Ao concluir uma entrega com commit, publique a branch de trabalho e a branch
de capturas no remoto e confirme os dois commits no GitHub.

## Testes

### Agente de segurança SQL

O [agente de revisão](docs/AGENTE-SEGURANCA.md) verifica o uso de SQL no aplicativo
e nos scripts. Rode `python -m unittest discover -s tests -p "test_seguranca_sql.py" -v`
para uma revisão local. A suíte do CI executa a regra em cada alteração coberta pelo fluxo.
Veja a [validação com dados fictícios](docs/IMAGENS/validacoes/2026-12-31-seguranca-sql/testes.png).


### Proteção contra picos

O Flask admite até oito requisições dinâmicas simultâneas por processo.
Quando a capacidade local se esgota, responde com HTTP 503 e indica uma
nova tentativa em dois segundos. O corpo das requisições lidas pelo Flask
tem limite de 128 KiB.

Para filtrar tráfego antes do Flask, configure no
[firewall da Vercel](https://vercel.com/docs/vercel-firewall/vercel-waf/rate-limiting)
limites iniciais por IP de 10 POSTs por minuto para entrada e cadastro e
120 requisições por minuto para a API, com resposta 429. Use os gráficos
do firewall, a latência e as conexões do Neon para ajustar os valores.
Dez mil requisições só servem como referência de capacidade quando se mede
o intervalo, a concorrência e quais rotas recebem esse volume.

### Deploy automático

O GitHub Actions valida cada push na branch `calendario-invest`. Se os dois
jobs de validação passarem, o workflow publica a pasta `calendario-invest` no
projeto de produção da Vercel e confere o carrossel no domínio público.

Configure `VERCEL_TOKEN` em **Settings → Secrets and variables → Actions** no
GitHub, com acesso ao projeto da Vercel. As variáveis do aplicativo, inclusive
`PIX_COPIA_COLA` se a contribuição estiver habilitada, ficam na Vercel.

Execute os testes sem iniciar o servidor:

```bash
.venv/bin/python -m unittest discover -s tests -v
node --test tests/arvore-financeira.test.js tests/metas.test.mjs
```

## Histórico

O projeto foi organizado e documentado em 18 de novembro de 2026 na branch
`calendario-invest` do repositório `aprendizado`. Consulte
[PASSOS.md](docs/PASSOS.md) para conhecer as etapas e
[ARQUITETURA.md](docs/ARQUITETURA.md) para entender a implementação.

A primeira versão permanece arquivada no commit `0306b84e`. A versão 2
adiciona várias metas e bancos e migra os dados antigos automaticamente.

## Melhorias futuras

A lupa **Buscar valor** encontra um número da meta em qualquer página e abre o depósito com o valor preenchido. Na simulação, o resultado permite marcar ou desmarcar o número diretamente.

### Grade paginada e impressão para marcação manual

A grade divide automaticamente os números em páginas quando eles não cabem na tela. Na impressão, a quantidade de números define as linhas e colunas para aproveitar a largura e a altura de uma folha A4 em paisagem. O valor da meta aparece como uma única marca-d'água clara na diagonal.

- Adicionar autenticação para separar os dados de diferentes pessoas.
- Permitir renomear bancos cadastrados.
- Migrar a persistência para um banco de dados quando o uso local deixar de
  ser suficiente.
- Permitir exportação e importação do progresso.
- Adicionar testes automatizados da interface no fluxo de integração.
