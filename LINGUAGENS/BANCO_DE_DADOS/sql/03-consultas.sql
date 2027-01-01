-- 1. Quem tem cadastro?
SELECT id, nome FROM leitor ORDER BY nome;

-- 2. Quem está com cada cópia emprestada?
SELECT l.nome, b.titulo, e.etiqueta, p.retirada
FROM emprestimo AS p
JOIN leitor AS l ON l.id = p.leitor_id
JOIN exemplar AS e ON e.id = p.exemplar_id
JOIN livro AS b ON b.id = e.livro_id
WHERE p.devolucao IS NULL
ORDER BY e.etiqueta;

-- 3. Quantas retiradas cada pessoa fez, incluindo as já devolvidas?
SELECT l.nome, COUNT(p.id) AS retiradas
FROM leitor AS l
LEFT JOIN emprestimo AS p ON p.leitor_id = l.id
GROUP BY l.id, l.nome
ORDER BY retiradas DESC, l.nome;

-- 4. Qual cópia está disponível?
SELECT e.etiqueta, b.titulo
FROM exemplar AS e
JOIN livro AS b ON b.id = e.livro_id
WHERE NOT EXISTS (
    SELECT 1 FROM emprestimo AS p
    WHERE p.exemplar_id = e.id AND p.devolucao IS NULL
)
ORDER BY e.etiqueta;
