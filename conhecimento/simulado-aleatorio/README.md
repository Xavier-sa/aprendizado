# Simulado aleatório

Abra o **Menu de estudos** pelo servidor PHP e selecione **Simulado aleatório**.
Cada rodada mistura duas questões diferentes de cada disciplina que tiver
pelo menos duas questões no [índice](../QUESTOES.md).

1. Digite seu nome ou apelido e responda a todas as questões. Você pode trocar suas escolhas antes de corrigir.
2. Selecione **Corrigir simulado** para ver os comentários.
3. Nas questões abertas, compare sua resposta com o gabarito e marque **Acertei**
   ou **Preciso revisar**. A nota final considera essa autoavaliação.
4. Confira o resultado por disciplina e selecione **Sortear nova rodada**.

A rodada é salva automaticamente após a correção e a última autoavaliação.
Aguarde **Rodada salva**. Se ocorrer uma falha, use **Tentar salvar novamente**.
Recarregar a página descarta uma rodada incompleta.

## Evolução e ranking

Em **Minha evolução**, veja os resultados por data, o desempenho acumulado por
matéria e a mudança desde a primeira rodada. **Baixar minhas respostas em JSON**
exporta o histórico do perfil atual, com os identificadores das questões,
as respostas, os gabaritos objetivos e os acertos. Uma resposta aberta tem
gabarito nulo e usa sua autoavaliação.

O **Ranking geral** exibe o nome escolhido, o número do perfil, as rodadas e
os acertos nas questões objetivas. A classificação usa a porcentagem acumulada
de acertos nessas questões. Em empate, vem primeiro quem respondeu mais
objetivas. Se os dois critérios coincidirem, a posição é compartilhada.

Use o mesmo nome, navegador e endereço do site para continuar seu perfil.
Um identificador local separa participantes com nomes iguais em navegadores
diferentes. Limpar o armazenamento do site perde o vínculo com o histórico.
Não há senha. Quem usar o mesmo navegador poderá consultar os perfis locais.
Use um apelido e evite dados pessoais nas respostas.

## Armazenamento no servidor

O PHP cria o arquivo **respostas.json** na primeira gravação a partir de
**respostas.modelo.json**. Por padrão, usa a pasta **~/.aprendizado/simulado-aleatorio**
da conta que executa o PHP. Para escolher outro destino, defina a variável de
ambiente **SIMULADO_DADOS** com um caminho absoluto, privado, persistente e
gravável fora do repositório e da raiz pública do servidor. Faça backup dessa
pasta. O arquivo reúne todos os participantes e não deve ser publicado.

O servidor alternativo **servir_menu.py** usa o PHP CLI para consultar e salvar
os resultados. Execute os dois servidores com o mesmo diretório de dados caso
queira compartilhar o ranking.

## Incluir questões

Mantenha cada enunciado e seu gabarito na aula. Cadastre o link uma vez no
índice, sob o título da disciplina com a quantidade de questões. Siga o
[modelo de questões objetivas](../portugues/09-verbos.md) com identificador
único e gabarito numerado na mesma ordem. Se houver um texto comum às
questões, coloque-o sob o título de nível dois **Texto de apoio**.
