# Agente de deploy na Hostinger

Consulte esta configuração ao preparar ou diagnosticar o deploy do menu PHP
em `estudo.wasxtech.com.br`. A decisão abaixo foi registrada a partir da
orientação da Hostinger compartilhada pelo responsável pelo projeto.

## Origem e destino

| Campo | Valor |
| --- | --- |
| Repositório GitHub | `Xavier-sa/aprendizado` |
| Branch remota de desenvolvimento | `conhecimento-basico/portugues-e-informatica` |
| Pasta de origem do aplicativo | `conhecimento/` |
| Branch de publicação no hPanel | `conhecimento-basico/portugues-e-informatica` |
| Diretório de instalação no hPanel | `public_html/estudo` |
| Subdomínio | `estudo.wasxtech.com.br` |

O deploy Git do hPanel instala a árvore da branch inteira em
`public_html/estudo`. O `.htaccess` na raiz do repositório redireciona
somente a URL inicial de `estudo.wasxtech.com.br` para `/conhecimento/`
com HTTP 302. O menu PHP é servido dessa subpasta.

## Preparação e verificação

1. Na revisão a publicar, confirme a presença de `.htaccess` na raiz do
   repositório e de `conhecimento/index.php`.
2. No hPanel, selecione o repositório e a branch de publicação acima. Se
   o formulário pedir a URL, use a URL Git do repositório, terminada em
   `aprendizado.git`.
3. Após o deploy, abra a raiz do subdomínio e confirme o redirecionamento
   para `/conhecimento/`. Teste os links do menu e uma questão interativa.

## Deploy automático

Use um único disparador para o site de estudos:

- **Integração Git nativa.** Se o hPanel mostrar **Auto-deployment**, habilite
  o recurso para a branch indicada na tabela. A Hostinger recebe o push e
  inicia o deploy. O CI do GitHub roda em paralelo nesse modo.
- **Webhook do hPanel.** Se o painel fornecer uma URL de webhook de deploy,
  cadastre-a como secret de Actions `HOSTINGER_ESTUDO_WEBHOOK_URL` no
  repositório. O workflow `conhecimento-fontes.yml` chama o webhook após
  validar as fontes e o PHP em pushes na branch de estudos.

O histórico de deploy do hPanel confirma se o commit foi publicado. Um
webhook aceito pelo servidor confirma o disparo da solicitação.

A branch de apresentação `docs/conhecimento-apresentacao` guarda o README
e as capturas. Se no futuro for preciso instalar somente os arquivos do
aplicativo, use uma branch de deploy com o conteúdo de `conhecimento/` na raiz.
