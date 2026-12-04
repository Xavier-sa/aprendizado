# Contraste e responsividade

O caderno de despesas usa os fundos claros dos controles compartilhados.
Os botões primários do caderno mantêm texto branco sobre fundo azul também
ao passar o ponteiro.

Foram capturadas as 10 páginas HTML em 320, 390, 768 e 1280 px. Painel,
simulação e apoio também foram capturados no tema claro. A simulação tem
registros com e sem o modal aberto. Os modais de depósito, meta e bancos
foram capturados em 390 e 1280 px.

O Chromium verificou que as páginas não excedem a largura da janela e que
os controles compartilhados ativos nas páginas auditadas atingem contraste
de pelo menos 4,5:1 com os fundos computados. As telas administrativas
usaram sessão e dados fictícios. A consulta de mês foi conferida pela
navegação. As rotas de API e envio de formulários são cobertas pela suíte
Flask conforme seus casos de teste, sem capturas de respostas JSON.
