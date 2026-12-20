# Conhecimentos básicos para concursos

[Comece pelos fundamentos de Português e Informática](FUNDAMENTOS.md)

## Menu central

- [Todas as questões, por disciplina e tópico](QUESTOES.md)
- [Como fazer o simulado aleatório](simulado-aleatorio/README.md)
- [Roteamento dos agentes especialistas](AGENTS.md)

### Rodar o menu pelo terminal

O menu usa PHP 8.2 com a extensão `mbstring`. Abra o terminal nesta pasta e execute:

```powershell
php -S 127.0.0.1:8000
```

Abra `127.0.0.1:8000` no navegador. Para encerrar o servidor, pressione
`Ctrl+C` no terminal.

Em Apache/XAMPP, acesse o `index.php` pela URL da pasta do projeto.

## Trilhas de estudo

- [Português](portugues/README.md)
- [Raciocínio lógico](raciocinio-logico/README.md)
- [Informática](informatica/README.md)
- [Conhecimentos específicos](conhecimentos-especificos/README.md)

Estude um tópico por vez. Leia a teoria, resolva os exercícios sem olhar o
gabarito e use os comentários para revisar os erros.

## Classificação por área da prova UFMS/FAPEC

**Retome pelo tópico 3 do [checklist de Português](portugues/CHECKLIST-UFMS-FAPEC.md).**
Resolva as [três primeiras questões da aula de formação de palavras](portugues/06-formacao-de-palavras.md#por-for-001--parassíntese)
e confira o gabarito ao fim da aula. Para começar do zero, siga a
[trilha de Português](portugues/README.md).

A tabela segue o [Edital PROGEP/UFMS nº 152/2026 consolidado pela FAPEC](https://portal.concurso.fundacaofapec.org.br/edital/ver/22),
seções 9 e 10 e Anexo V. A cobertura indica o material disponível na pasta.
Registre seu progresso individual no checklist.

| Área da prova | Questões na prova | Pontos | Cobertura e próxima etapa |
| --- | ---: | ---: | --- |
| Língua Portuguesa | 15 | 15 | Revisão básica dos 12 tópicos com 82 exercícios. Retome formação de palavras e depois avance para semântica. |
| Língua Inglesa | 5 | 5 | Sem aulas. Comece por sentido global do texto e cognatos. |
| Legislação | 10 | 20 | Sem aulas. Comece pelos arts. 37 a 41 da Constituição Federal. |
| Raciocínio Lógico | 10 | 20 | Pasta sem exercícios ou aulas. Comece por proposições, conectivos e tabelas-verdade. |
| Conhecimentos Específicos | 20 | 40 | Depende do cargo. Há 9 exercícios de Informática relacionados aos códigos 304 a 307. |
| **Total** | **60** | **100** | **91 exercícios autorais disponíveis** |

**Prioridade de estudo.** A prova exige pelo menos 50 pontos e elimina quem
zerar qualquer área (itens 10.1 e 10.2). Inclua Inglês, Legislação e
Raciocínio Lógico no próximo ciclo. Essas três áreas somam 45 pontos.
Confirme o código do cargo para direcionar os 40 pontos de Específicos.

### Como usar os 91 exercícios

A [trilha básica](portugues/README.md) reúne 72 questões de Português. A tabela a seguir classifica os 10 exercícios complementares de Português e os 9 de Informática.

Os números dos tópicos abaixo seguem o checklist de Português. **Direto**
indica que o exercício pratica um conteúdo expresso no Anexo V. **Apoio**
indica uma habilidade que ajuda a estudar o conteúdo. Essa classificação
não mede a frequência de cobrança da banca.

| Aula | Exercícios | Relação com o programa |
| --- | --- | --- |
| [Fonologia e ortografia](portugues/01-fonologia-e-ortografia.md) | POR-FON-001 a 003 | Apoio aos tópicos 1 e 2. Letras, fonemas e encontros ajudam a entender a grafia e a divisão silábica. |
| [Hiato e acentuação](portugues/01-fonologia-e-ortografia.md#hiato-e-acentuação) | POR-FON-004 | Direto, tópico 2. Acentuação de vogais em hiato. |
| [Morfologia](portugues/02-morfologia-exercicios.md) | POR-MOR-001 e 002 | Direto. A primeira questão trata de substantivos (5) e a segunda, de estrutura e flexão (3). |
| [Sintaxe](portugues/03-sintaxe-basica.md) | POR-SIN-001 a 004 | Direto. Termos da oração (8) e período composto (9). A questão 003 também explora o efeito das vírgulas (11). |
| [Hardware e software](informatica/01-hardware-e-software.md) | INF-BAS-001 a 005 | Direto para os códigos 304 a 307, itens 1 e 2. Componentes, memória, periféricos, programas, drivers e firmware. |
| [Atalhos do Windows 11](informatica/02-atalhos-windows.md) | INF-ATA-001 a 004 | Apoio ao item 2 dos mesmos códigos. Prática de arquivos, janelas e processos. |

Informática é uma trilha separada no menu. Para **Suporte Tecnológico e
Audiovisual** (304 a 307), conte essas questões em Específicos uma única
vez. Para outro cargo, confira o programa correspondente no Anexo V.

**Formato de treino.** Há 72 questões com cinco alternativas, 8 abertas e 11 com quatro alternativas.
Use-as para revisão. Em simulados deste edital, use cinco alternativas
de A a E e uma única resposta correta (item 9.18).

## Fontes e revisão

O esquema e a carga inicial por disciplina estão em [Banco de dados](banco/README.md).

Cada aula em Português precisa de uma seção `## Fontes` com links HTTPS para
as instituições aprovadas no [validador](validar_fontes.py). A FAPEC é a
referência para editais, cadernos e gabaritos. As referências oficiais de ensino
e ortografia sustentam a teoria.

Marque exercícios criados para estudo como **autorais**. Ao comentar uma
questão oficial, indique concurso, ano, cargo e número da questão, e vincule
o caderno e o gabarito definitivo. Confira se houve anulação.

Execute `python conhecimento/validar_fontes.py` na raiz. O CI verifica
presença e origem das referências. Na revisão do PR, abra as fontes e
confira se sustentam as afirmações e os gabaritos.
