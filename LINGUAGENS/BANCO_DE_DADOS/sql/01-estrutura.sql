-- DDL | Crie as tabelas em um banco SQLite vazio.
-- Ative a verificação das chaves estrangeiras em cada conexão.
PRAGMA foreign_keys = ON;

CREATE TABLE leitor (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL CHECK (length(trim(nome)) > 0)
);

CREATE TABLE livro (
    id     INTEGER PRIMARY KEY,
    titulo TEXT NOT NULL
);

-- A etiqueta identifica a cópia física na estante.
CREATE TABLE exemplar (
    id       INTEGER PRIMARY KEY,
    etiqueta TEXT NOT NULL UNIQUE,
    livro_id INTEGER NOT NULL REFERENCES livro(id)
);

-- Uma nova retirada gera uma nova linha, mesmo se o leitor e a cópia se repetirem.
-- A aplicação deve fornecer datas reais no formato AAAA-MM-DD.
CREATE TABLE emprestimo (
    id           INTEGER PRIMARY KEY,
    leitor_id    INTEGER NOT NULL REFERENCES leitor(id),
    exemplar_id  INTEGER NOT NULL REFERENCES exemplar(id),
    retirada     TEXT NOT NULL,
    devolucao    TEXT,
    CHECK (devolucao IS NULL OR devolucao >= retirada)
);

-- Apenas empréstimos ainda abertos participam deste índice do SQLite.
CREATE UNIQUE INDEX uma_retirada_aberta
    ON emprestimo (exemplar_id) WHERE devolucao IS NULL;
