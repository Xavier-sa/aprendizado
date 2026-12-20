-- Treino reversível. Use o banco de estudo com os dados iniciais.
BEGIN;

-- Veja a linha antes de alterá-la.
SELECT * FROM emprestimo WHERE id = 2;
UPDATE emprestimo SET devolucao = '2026-03-12'
WHERE id = 2 AND devolucao IS NULL;

-- A01 já pode ser emprestado de novo.
INSERT INTO emprestimo (id, leitor_id, exemplar_id, retirada)
VALUES (4, 3, 1, '2026-03-13');

-- Simule a exclusão de um cadastro criado por engano e sem vínculos.
INSERT INTO leitor (id, nome) VALUES (99, 'Teste');
SELECT * FROM leitor WHERE id = 99;
DELETE FROM leitor WHERE id = 99;

SELECT * FROM emprestimo WHERE exemplar_id = 1 ORDER BY retirada;
ROLLBACK;

-- Após desfazer, a retirada 4 desaparece e a 2 volta a ficar aberta.
SELECT * FROM emprestimo WHERE exemplar_id = 1 ORDER BY retirada;
