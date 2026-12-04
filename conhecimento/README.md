# Conhecimentos básicos para concursos

## Menu central

- [Todas as questões, por disciplina e tópico](QUESTOES.md)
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
