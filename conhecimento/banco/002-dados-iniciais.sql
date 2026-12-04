USE conhecimento;

START TRANSACTION;

INSERT INTO disciplinas (slug, nome) VALUES
  ('portugues', 'Português'),
  ('informatica', 'Informática'),
  ('raciocinio-logico', 'Raciocínio lógico'),
  ('conhecimentos-especificos', 'Conhecimentos específicos')
ON DUPLICATE KEY UPDATE nome = VALUES(nome);

-- Português
INSERT INTO topicos (disciplina_id, slug, nome)
SELECT id, 'fonologia-e-ortografia', 'Fonologia e ortografia' FROM disciplinas WHERE slug = 'portugues'
UNION ALL SELECT id, 'morfologia', 'Morfologia' FROM disciplinas WHERE slug = 'portugues'
UNION ALL SELECT id, 'sintaxe', 'Sintaxe' FROM disciplinas WHERE slug = 'portugues'
ON DUPLICATE KEY UPDATE nome = VALUES(nome);

-- Informática
INSERT INTO topicos (disciplina_id, slug, nome)
SELECT id, 'hardware-e-software', 'Hardware e software' FROM disciplinas WHERE slug = 'informatica'
UNION ALL SELECT id, 'atalhos-do-windows', 'Atalhos do Windows' FROM disciplinas WHERE slug = 'informatica'
ON DUPLICATE KEY UPDATE nome = VALUES(nome);

COMMIT;
