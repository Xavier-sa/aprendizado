# Simulado aleatório

Siga as setas vermelhas para fazer sua primeira rodada. As imagens mostram
uma participante fictícia. Suas questões e a ordem delas podem mudar a cada
sorteio.

## 1. Abra o simulado

No [Menu de estudos](../README.md), selecione **Simulado aleatório**.
Cada rodada traz duas questões diferentes de cada disciplina que tiver
pelo menos duas questões no [índice](../QUESTOES.md).

![Seta vermelha aponta para o link Simulado aleatório no menu de estudos](capturas/01-menu.png)

## 2. Informe seu nome ou apelido

Digite o nome que você quer mostrar no ranking. Para continuar seu histórico,
use o mesmo nome, navegador e endereço do site.

![Seta vermelha indica o campo Nome ou apelido no ranking](capturas/02-nome.png)

## 3. Escolha uma alternativa

Marque uma resposta por questão. Você pode mudar de ideia até pedir a correção.

![Seta vermelha indica a alternativa selecionada em uma questão de Informática](capturas/03-alternativa.png)

## 4. Escreva as respostas abertas

Se aparecer uma caixa de texto, escreva a resposta com suas palavras.
Se todas as perguntas tiverem alternativas, vá direto ao passo 5.

![Seta vermelha aponta para a caixa de resposta de uma questão de Português](capturas/04-aberta.png)

## 5. Corrija o simulado

Depois de responder a todas as questões, selecione **Corrigir simulado**
no fim da página. A partir desse momento, suas respostas ficam bloqueadas.

![Seta vermelha indica o botão Corrigir simulado abaixo da última questão](capturas/05-corrigir.png)

## 6. Avalie as respostas abertas

Compare cada resposta aberta com o gabarito. Marque **Acertei** se a resposta
estiver correta ou **Preciso revisar** se tiver errado. A nota final aparece
quando você terminar todas as autoavaliações.

![Seta vermelha aponta para Acertei ao lado da opção Preciso revisar, abaixo do gabarito](capturas/06-avaliar.png)

## 7. Confira se a rodada foi salva

Volte ao topo da página e confira os acertos por matéria. Aguarde a mensagem
**Rodada salva**. Se houver uma falha, selecione **Tentar salvar novamente**
antes de sair. Recarregar a página descarta uma rodada incompleta.

![Seta vermelha destaca a confirmação Rodada salva abaixo do resultado](capturas/07-resultado.png)

## 8. Acompanhe sua evolução

Em **Minha evolução**, confira o desempenho por matéria e os resultados por
data. Se quiser guardar uma cópia, selecione **Baixar minhas respostas em JSON**.
O arquivo inclui os identificadores das questões, suas respostas, os gabaritos
objetivos e os acertos. Nas questões abertas, o gabarito fica nulo e o acerto
vem da sua autoavaliação.

![Seta vermelha indica o botão para baixar o histórico em JSON em Minha evolução](capturas/08-evolucao.png)

## 9. Consulte o ranking

Abra **Ranking geral**. A classificação considera o percentual acumulado de
acertos nas questões objetivas. Em caso de empate, fica à frente quem respondeu
mais objetivas. Se os dois critérios coincidirem, a posição é compartilhada.

Neste exemplo, Ana acertou **2 de 4** na rodada. Um acerto veio da questão
aberta, então o ranking registra **1 de 3** nas objetivas.

![Seta vermelha aponta para Ranking geral, com a classificação de Ana nas questões objetivas](capturas/09-ranking.png)

## 10. Comece outra rodada

Revise os comentários das questões que errou. No fim da página, selecione
**Sortear nova rodada** para receber outra combinação de perguntas.

![Seta vermelha aponta para o botão Sortear nova rodada após o último comentário](capturas/10-nova-rodada.png)

## Privacidade do perfil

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
