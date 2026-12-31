# Privacidade e rotina de operação

Revisão de 31/12/2026. O responsável pelo projeto deve nomear responsáveis e substitutos, registrar decisões e testar o canal publicado antes da liberação. Este roteiro distingue o que o aplicativo já executa das tarefas que exigem acesso aos fornecedores.

## Mapa de dados

| Tratamento | Finalidade e hipótese para validação pelo controlador | Prazo e descarte |
| --- | --- | --- |
| Cadastro, senha com hash, metas, depósitos, rótulos e despesas | Operação solicitada pelo usuário. Avaliar execução de contrato, art. 7º, V. | Até correção ou exclusão na base ativa. Revisar contas inativas trimestralmente. Desativar preserva os vínculos. |
| Versão e data dos termos e da ciência do aviso | Demonstrar a informação prestada e o aceite. Validar fundamento e exigências de guarda. | Enquanto existir a conta. Registros anteriores podem ficar sem versão. Arquivar publicamente os textos por versão no Git. |
| Acessos e alterações | Controle de acesso e apuração. Avaliar legítimo interesse, necessidade e salvaguardas antes da publicação. | A tela exibe até 20 eventos em 90 dias. Agendar expurgo diário e verificar a execução. Confirmar obrigações legais específicas de guarda dos registros de conexão e aplicação com o controlador. |
| Atendimento | Responder ao titular e demonstrar a resposta. | Guardar apenas protocolo, categoria, decisão, fundamento e datas pelo período aprovado. Fixar a retenção da caixa postal antes do uso. |
| Hospedagem, banco, logs e cópias | Operação e recuperação na Vercel e Neon. | Confirmar prazo de rotação, regiões, suboperadores, IP, transferências e descarte nos contratos. Publicar os prazos após a verificação. |

A ciência do aviso e o aceite dos termos têm registros distintos. Se surgir uma finalidade opcional, documentar a base aplicável. Quando depender de consentimento, oferecer escolha separada, desmarcada por padrão, registrar finalidade, versão, data e revogação, testar a retirada e interromper o uso correspondente.

## Atendimento e anonimização

1. Receber o pedido em xavier@wasxtech.com.br, atribuir protocolo, registrar data, responsável e prazo em sistema restrito. Conferir a identidade de modo proporcional. Evitar cópias de documentos.
2. Confirmar o tratamento ou fornecer acesso simplificado de imediato. Para declaração completa, verificar o prazo de até 15 dias do art. 19 da LGPD e eventual regra específica. Identificar origem, critérios, finalidade, destinatários e dados ausentes.
3. Para correção de e-mail, verificar a titularidade antes de mudar o identificador de login. Para exclusão administrativa, transferir a função, conferir despesas e vínculos e obter confirmação. Registrar a decisão e informar terceiros aplicáveis. Comunicar eventuais retenções obrigatórias e seu fundamento.
4. Para pedidos de anonimização, determinar se os dados precisam ser mantidos. Preferir eliminação quando cabível. Para estatísticas, retirar nomes, identificadores, textos livres, datas e valores individuais, agregar períodos e categorias e suprimir grupos pequenos ou singulares. Testar se outra fonte permite reidentificação. Se houver risco, tratar o resultado como pessoal. Nomes fictícios na prévia são uma proteção parcial.
5. Entregar cópias em canal autenticado. Excluir arquivos de trabalho depois da conferência. Usar somente exemplos sintéticos em treinamento, testes, capturas e relatórios públicos.

## Segurança e manutenção

- Em cada publicação, exigir HTTPS na borda, confirmar o redirecionamento, o cookie seguro, a configuração do segredo por ambiente e o TLS do Neon com validação de identidade. Na Vercel o código exige SECRET_KEY e DATABASE_URL e usa `sslmode=verify-full` com os certificados do Certifi. Se houver falha de confiança, revisar certificados, nome do host e versão da biblioteca. [TLS do PostgreSQL](https://www.postgresql.org/docs/current/libpq-ssl.html)
- Exigir evidência de criptografia de volumes, réplicas, backups e dispositivos. Restringir as chaves a operadores autorizados e revisar sua rotação. As senhas usam o hash do Werkzeug. O JSONB financeiro é legível por quem tiver acesso ao banco. Não registrar segredos, dados bancários, textos ou corpos de requisição nos logs. Restringir o acesso aos relatórios.
- Diariamente executar `flask --app app expurgar-acessos` em executor privado com a conexão do ambiente. Alertar se houver falha ou atraso. O comando elimina apenas eventos anteriores à janela de 90 dias. Preservar evidências de incidentes em repositório segregado antes do descarte. Registrar contagem e hora do expurgo.
- Ativar alertas contínuos de vulnerabilidades e dependências no repositório. Monitorar falhas de entrada, picos de 403/5xx, acessos administrativos e erros de backup. Configurar limites de tentativas na borda, validar com dados fictícios e testar os alertas. Revisar semanalmente os alertas e atribuir responsável, prazo e evidência de correção.
- Trimestralmente, revisar perfis, privilégios, avisos, formulários, fornecedores, contratos, licenças do código, dependências e mídia. Repetir ao mudar a coleta ou o fornecedor. Conferir vencimentos com 60 dias de antecedência. Manter parecer, versão e comprovantes fora do repositório público. Atualizar VERSAO_AVISO e revisar a necessidade de informar usuários antigos.
- Treinar a equipe na admissão e semestralmente. Exercitar um pedido de correção e um envio indevido, conferir a identidade do solicitante e simular o escalonamento. Registrar presença e pontos de melhoria em local restrito. Proteger telas, bloquear estações, limitar visitantes, guardar mídias em armário trancado e exigir descarte seguro. Solicitar evidências de segurança física dos datacenters.

## Cópias e restauração

O teste `test_restauracao_de_copia_json_em_diretorio_isolado` grava dados fictícios, copia e restaura em diretório temporário. Valida o identificador da meta, o depósito e a retirada do campo histórico detalhes na próxima gravação. O arquivo de origem permanece intacto. A API ignora detalhes antigos. O próximo salvamento persiste a remoção. Revisar contas inativas e cópias antes de tratar o saneamento histórico como completo. Use somente dados fictícios no modo local.

Para o Neon, aprovar a perda máxima tolerável, o tempo de recuperação e a retenção. Conferir cobertura diária e testar trimestralmente, também antes de migrações. Restaurar em projeto isolado com acesso restrito, bloquear integrações e testar uma conta fictícia com metas, depósitos e despesas. Comparar contagens, vínculos e valores, repetir as exclusões posteriores à cópia antes de reabrir acesso e verificar a separação entre contas. Registrar data, tempo real, ponto recuperado, responsável e resultado. Descartar o ambiente de teste após aprovação. Se falhar, suspender a mudança, preservar a origem e corrigir a recuperação.

## Incidentes e vazamento

1. Quem identificar o incidente deve acionar imediatamente o responsável pelo tratamento e a equipe técnica por canal privado. Registrar hora de descoberta, ciência do controlador, sistemas, titulares, categorias, extensão e consequências. Proteger evidências com acesso restrito.
2. Isolar o componente afetado, suspender acessos comprometidos, trocar segredos expostos, verificar terceiros e testar a correção antes da recuperação. Registrar as decisões, inclusive a decisão fundamentada de dispensar a comunicação.
3. O controlador avalia risco ou dano relevante. Se aplicável, comunicar à ANPD e aos titulares. A regra geral é de três dias úteis a partir da ciência de que dados pessoais foram afetados. Verificar prazos especiais. Informar em linguagem direta o ocorrido, dados envolvidos, riscos, medidas, canal e orientações. Complementar a comunicação preliminar conforme o regulamento. [Orientação da ANPD](https://www.gov.br/anpd/pt-br/canais_atendimento/agente-de-tratamento/comunicado-de-incidente-de-seguranca-cis)
4. Manter o registro restrito de incidentes por pelo menos cinco anos conforme o art. 10 da Resolução CD/ANPD 15/2024. Distinguir esse registro dos eventos rotineiros da conta. Rever controles, treinamento e política após cada incidente.

## Registro de revisão

Em cada ciclo guardar em ambiente restrito a data, a pessoa responsável, o controle verificado, a evidência, o resultado, a correção, o prazo e a data de reavaliação. A evidência local cobre testes automatizados e telas fictícias. Faltam a homologação no PostgreSQL, a configuração dos agendamentos, as confirmações contratuais e a validação organizacional.

[LGPD, arts. 6º a 12, 15 a 20 e 46 a 50](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)
