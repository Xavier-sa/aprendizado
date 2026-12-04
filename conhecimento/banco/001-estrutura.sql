CREATE DATABASE IF NOT EXISTS conhecimento
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE conhecimento;

CREATE TABLE IF NOT EXISTS disciplinas (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  slug VARCHAR(80) NOT NULL UNIQUE,
  nome VARCHAR(120) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS topicos (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  disciplina_id INT UNSIGNED NOT NULL,
  slug VARCHAR(80) NOT NULL,
  nome VARCHAR(120) NOT NULL,
  UNIQUE KEY uq_topicos_disciplina_slug (disciplina_id, slug),
  CONSTRAINT fk_topicos_disciplina FOREIGN KEY (disciplina_id) REFERENCES disciplinas (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS questoes (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  topico_id INT UNSIGNED NOT NULL,
  codigo VARCHAR(40) NOT NULL UNIQUE,
  titulo VARCHAR(160) NOT NULL,
  enunciado TEXT NOT NULL,
  formato ENUM('aberta', 'multipla_escolha') NOT NULL,
  origem ENUM('autoral', 'oficial', 'nao_identificada') NOT NULL DEFAULT 'nao_identificada',
  gabarito_aberto TEXT,
  comentario TEXT,
  referencia VARCHAR(500),
  CONSTRAINT fk_questoes_topico FOREIGN KEY (topico_id) REFERENCES topicos (id),
  CONSTRAINT chk_questoes_gabarito CHECK (formato = 'aberta' OR gabarito_aberto IS NULL)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS alternativas (
  questao_id INT UNSIGNED NOT NULL,
  letra CHAR(1) NOT NULL,
  texto TEXT NOT NULL,
  correta BOOLEAN NOT NULL DEFAULT FALSE,
  questao_com_gabarito INT UNSIGNED AS (CASE WHEN correta = 1 THEN questao_id ELSE NULL END) STORED,
  PRIMARY KEY (questao_id, letra),
  UNIQUE KEY uq_alternativas_gabarito (questao_com_gabarito),
  CONSTRAINT chk_alternativas_correta CHECK (correta IN (0, 1)),
  CONSTRAINT fk_alternativas_questao FOREIGN KEY (questao_id) REFERENCES questoes (id)
) ENGINE=InnoDB;
