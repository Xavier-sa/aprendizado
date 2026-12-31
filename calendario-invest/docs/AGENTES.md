# Agentes do Calendário Invest

Cada papel tem um escopo e verificações próprias. A pessoa responsável pela
tarefa integra os resultados e revisa o diff.

| Agente | Escopo | Verificação |
| --- | --- | --- |
| Frontend e design | Templates, CSS, JavaScript, carrossel, formulários e estados visuais. | Conferir em celular e desktop, navegar por teclado e validar sintaxe JavaScript. |
| Responsividade | Cabeçalho, grades, resumos, modais e áreas com rolagem em telas estreitas. | Reproduzir em 320, 390, 768 e 1280 px. Conferir ausência de rolagem horizontal na página, nomes longos, controles de administrador, foco e legibilidade. Guardar captura com dados fictícios. |
| Backend | Rotas Flask, autenticação, cálculo de metas, Neon e persistência local. | Rodar testes, verificar autorização por usuário e preservar compatibilidade dos dados. |
| DevOps | GitHub Actions, testes, permissões e fluxo de integração. | Conferir gatilhos, jobs obrigatórios e uso de segredos. |
| Vercel | Deploy, domínio, configuração de ambiente e diagnóstico de publicação. | Confirmar projeto, branch, commit e resposta do domínio após publicar. |
| Capacidade e disponibilidade | Limites no Flask, firewall da Vercel e saúde do Neon. | Testar saturação em ambiente isolado, acompanhar latência, conexões e respostas 429, 503 e 5xx. Confirmar o README e a sincronização da branch de capturas na entrega. |
| Redes e conectividade | Resolução DNS, HTTPS público, conectividade com o Neon e diagnóstico de rede. | Usar o checklist abaixo quando houver mudança de domínio, integração ou incidente de conectividade. |
| Atendimento LGPD | Solicitações, transparência e minimização. | Testar consulta, correção e exclusão com duas contas fictícias. Registrar prazo, retorno e descarte no [plano de privacidade](PRIVACIDADE.md). |
| Operação LGPD | Backups, incidentes, contratos e formação. | Conferir a restauração em ambiente isolado, o expurgo e as evidências de revisão. Escalar incidentes ao responsável pelo tratamento. |
| [Segurança SQL](AGENTE-SEGURANCA.md) | Consultas PostgreSQL, validação de entradas e separação entre contas. | Conferir consultas literais, parâmetros e autorização. Executar a suíte de segurança em ambiente isolado. |
| Segurança e privacidade | Sessão, controles administrativos, isolamento de dados e exposição no Git. | Revisar de forma defensiva e testar com dados fictícios. Tratar relatos sensíveis em privado. |
| Revisão jurídica e fiscal | Termos, LGPD, licença do código e apoio voluntário. | Consultar fontes oficiais brasileiras, documentar premissas e encaminhar decisões de enquadramento para revisão profissional. |

## Checklist de redes e conectividade

As 30 siglas do vídeo foram classificadas pelo uso no Calendário Invest.
Marque cada item quando a verificação aplicável tiver evidência.

### Cobertura existente

- [ ] **DNS, HTTP, HTTPS** — Vercel e Segurança e privacidade. Após mudança de domínio ou deploy, conferir resolução DNS, redirecionamento HTTP para HTTPS, certificado e resposta do domínio.
- [ ] **TCP** — Backend. Em incidentes, verificar a conexão com o Neon, o tempo limite de conexão e a consulta de leitura em ambiente autorizado.

### Cobertura acrescentada ao papel de Redes e conectividade

- [ ] **IP, WAN** — Em falhas de acesso, comparar o resultado por duas redes e consultar o estado da Vercel e do Neon.
- [ ] **TTL** — Antes de mudar registros DNS, registrar o TTL e considerar o tempo de cache na validação. O TTL de pacotes é relevante em diagnósticos de rota.
- [ ] **ICMP, MTU** — Se houver suspeita de problema de rota ou de tamanho de pacote, usar diagnósticos autorizados e confirmar o impacto por HTTPS. A ausência de resposta a ping, por si só, é inconclusiva.
- [ ] **NTP** — Se houver divergência em horários de logs ou certificados, conferir o relógio do ambiente sob controle da equipe e distinguir sincronização de relógio de fuso horário.

### Aplicáveis somente se a infraestrutura ou as integrações mudarem

- [ ] **UDP, NAT, VPN, QoS** — Redes e conectividade. Revisar quando uma integração depender de UDP ou a equipe passar a operar rede privada, VPN ou priorização de tráfego.
- [ ] **SMTP, POP3, IMAP** — Backend e Segurança e privacidade. Revisar SMTP se houver envio de e-mail e POP3 ou IMAP se o projeto passar a ler caixas postais.
- [ ] **FTP** — DevOps. Revisar requisitos de transferência se surgir integração legada e priorizar um canal autenticado e criptografado.
- [ ] **DHCP, MAC, LAN, SSID, ARP, VLAN, PoE** — Redes e conectividade. Revisar se o projeto passar a operar rede local ou equipamentos próprios.
- [ ] **BGP, OSPF, STP, RIP, SNMP** — Redes e conectividade. No ambiente gerenciado, correlacionar incidentes com os provedores. Revisar a configuração desses protocolos se a equipe assumir roteadores, switches ou monitoramento de equipamentos.

## Limites operacionais

- Mantenha o produto focado no planejamento de metas e registro manual.
- Preserve credenciais nas configurações da Vercel e do GitHub Actions.
- Teste operações de escrita em ambiente isolado.
- Restrinja deploys, mudanças de DNS e alterações em dados ao escopo autorizado.
- Consulte [revisão operacional](REVISAO-OPERACIONAL.md) para pendências de
  privacidade, licença, segurança e apoio voluntário.
