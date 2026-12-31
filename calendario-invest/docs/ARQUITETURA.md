# Arquitetura

## Visão geral

O Calendário Invest usa uma arquitetura web pequena com três partes:

1. O Flask entrega a página e expõe a API HTTP.
2. O JavaScript consome a API e atualiza a interface.
3. O PostgreSQL Neon persiste os dados em produção; `depositos.json` é o
   fallback para desenvolvimento local e testes.

## Fluxo principal

1. A página pública em `/` apresenta o tutorial e aponta para `/entrar`. O painel autenticado fica em `/painel`.
2. O Flask exige uma sessão autenticada e identifica o usuário.
3. O Flask carrega somente os dados desse usuário e renderiza `templates/index.html`.
4. O frontend solicita `GET /api/dados`.
5. A API calcula o resumo e devolve JSON.
6. O frontend agrupa as metas por categoria ou, se nenhuma estiver classificada, por situação. A busca e os filtros operam sobre a lista recebida. Só a seleção de uma meta troca o calendário ativo.
7. Alterações de meta, banco ou depósito passam pela API antes da gravação.

## Cálculo da tabela

A Árvore Financeira usa `meta_ativa.total`, `meta_ativa.meta` e as chaves de
`meta_ativa.depositos` para calcular a estrutura, a etapa e as folhas. Cada
posição possui uma chave única e o servidor atualiza a posição ao editar
um depósito. A árvore é reconstruída no carregamento do painel e após cada
operação, sem estado adicional no banco. O componente fica oculto na impressão.

A quantidade é o menor inteiro `n` cuja soma sequencial alcança a meta:

```text
1 + 2 + ... + n = n × (n + 1) / 2
```

O backend calcula:

```text
n = teto((raiz(1 + 8 × meta) - 1) / 2)
```

O arredondamento para cima garante que a soma sugerida nunca fique abaixo do
objetivo.

## API

| Método | Rota | Finalidade |
| --- | --- | --- |
| `GET/POST` | `/entrar` | Autentica uma conta. |
| `GET` | `/simular` | Abre o calendário de simulação público. |
| `POST` | `/api/simulacoes` | Salva a simulação como uma nova meta na conta autenticada. |
| `GET/POST` | `/cadastro` | Cria uma conta. |
| `POST` | `/sair` | Encerra a sessão. |
| `GET` | `/admin/usuarios` | Lista contas para administradores. |
| `GET` | `/admin/usuarios/<uuid:usuario_id>/metas` | Mostra ao administrador ativo os resumos das metas de uma conta, em modo de leitura. |
| `GET` | `/admin/usuarios/<uuid:usuario_id>/painel` | Renderiza o painel em leitura com bancos fictícios e marcações ilustrativas, sem trocar a sessão. |
| `GET` | `/admin/despesas` | Lista as despesas privadas da conta administradora atual. |
| `POST` | `/admin/despesas/<id>/editar` | Atualiza valor e situação de uma despesa da própria conta administradora. |
| `POST` | `/admin/usuarios/<id>/editar` | Edita uma conta. |
| `POST` | `/admin/usuarios/<id>/alternar` | Ativa ou desativa uma conta. |
| `POST` | `/admin/usuarios/<id>/excluir` | Exclui uma conta e seus dados. |
| `GET` | `/` | Renderiza a interface. |
| `GET/POST` | `/meus-dados` | Lê a própria conta, corrige o nome ou remove a conta comum com confirmação, senha e token de sessão. |
| `GET` | `/api/dados` | Retorna metas, bancos e a meta ativa. |
| `POST` | `/api/metas` | Cria e seleciona uma meta. |
| `PUT` | `/api/metas/<meta_id>` | Atualiza uma meta. |
| `DELETE` | `/api/metas/<meta_id>` | Remove uma meta, exceto a última. |
| `POST` | `/api/metas/<meta_id>/selecionar` | Seleciona a meta ativa. |
| `POST` | `/api/bancos` | Cadastra um banco. |
| `PUT` | `/api/bancos/<banco_id>` | Renomeia um banco. |
| `DELETE` | `/api/bancos/<banco_id>` | Remove um banco que não esteja em uso. |
| `POST` | `/api/metas/<meta_id>/depositos/<numero>` | Cria ou atualiza um depósito. |
| `DELETE` | `/api/metas/<meta_id>/depositos/<numero>` | Remove um depósito. |

`GET /api/depositos` continua disponível para leitura da meta ativa por
compatibilidade com a primeira versão.

## Persistência

O arquivo JSON tem a seguinte estrutura:

```json
{
  "versao": 2,
  "meta_ativa_id": "meta_123",
  "metas": [
    {
      "id": "meta_123",
      "nome": "Reserva",
      "categoria": "Reserva de emergência",
      "valor": 23450.0,
      "depositos": {}
    }
  ],
  "bancos": [
    {
      "id": "banco_123",
      "nome": "Meu banco"
    }
  ]
}
```

A categoria é opcional e usa as opções de `CATEGORIAS_META` em `app.py`.
A ausência do campo em uma criação e a string vazia indicam uma meta sem
categoria. Na edição, omitir o campo preserva a categoria atual e enviar
`""` retira a classificação. A API rejeita categorias desconhecidas.
Os documentos da versão 2 continuam válidos sem alteração de esquema.
O resumo calcula a situação com o total guardado. A meta fica **Não iniciada**
com total zero, **Em andamento** até atingir o valor alvo e **Concluída**
ao alcançar ou superar esse valor.

Ao ler o formato da primeira versão, o backend cria `Meta 1` com o identificador
`meta_legada`, que permanece estável entre a leitura e a primeira edição.
O backend também converte os nomes de bancos encontrados em cadastros e
associa os depósitos aos novos identificadores. A migração só é gravada junto
com a próxima alteração do usuário.

No modo local, o aplicativo escreve primeiro em um arquivo temporário no mesmo
diretório e depois usa substituição atômica. Em produção, cada atualização é
gravada transacionalmente no documento JSONB mantido pelo Neon.

### Execução na Vercel

Na Vercel, o aplicativo usa PostgreSQL Neon quando `DATABASE_URL` está
definida. Contas ficam em `usuarios` e cada estado JSONB fica em
`calendario_estado_usuario`, ligado ao proprietário por chave estrangeira.
As tabelas são criadas automaticamente. O arquivo JSON permanece como
fallback para desenvolvimento local e testes.

A consulta administrativa de metas verifica a sessão e o papel de administrador
ativo antes de consultar o UUID solicitado. A junção com `usuarios` distingue
uma conta sem estado de uma conta inexistente (HTTP 404). O servidor não cria
estado na consulta e não troca o proprietário da sessão. O HTML recebe apenas
o nome do titular e os resumos calculados sem IDs, bancos ou lançamentos.
A resposta usa `Cache-Control: private, no-store`. As rotas pessoais da API
continuam vinculadas à conta da sessão.

As despesas pessoais administrativas ficam na tabela relacional
`despesas_admin`, separadas pelo `usuario_id`. As duas rotas usam a validação
de sessão e de papel `admin`, e a atualização também filtra pelo proprietário;
por isso uma conta comum não recebe nem altera esses valores.

## Limites atuais

- Não existe recuperação de senha por e-mail.
- Não existe sincronização com instituições bancárias.
- O servidor embutido do Flask serve somente para desenvolvimento.

