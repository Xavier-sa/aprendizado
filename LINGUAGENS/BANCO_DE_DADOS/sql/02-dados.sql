-- DML | Dados fictícios. Execute uma vez após criar a estrutura.
BEGIN;
INSERT INTO leitor (id, nome) VALUES
    (1, 'Ana'), (2, 'Beto'), (3, 'Cris');

INSERT INTO livro (id, titulo) VALUES
    (1, 'O mapa azul'), (2, 'Jardim de papel');

INSERT INTO exemplar (id, etiqueta, livro_id) VALUES
    (1, 'A01', 1), (2, 'A02', 1), (3, 'B01', 2);

INSERT INTO emprestimo (id, leitor_id, exemplar_id, retirada, devolucao) VALUES
    (1, 2, 1, '2026-03-01', '2026-03-05'),
    (2, 1, 1, '2026-03-08', NULL),
    (3, 2, 3, '2026-03-09', NULL);
COMMIT;
