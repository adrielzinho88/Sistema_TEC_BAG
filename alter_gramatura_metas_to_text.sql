-- Altera o tipo da coluna gramatura para permitir multiplos valores.
-- Postgres:
ALTER TABLE metas_premiacao
    ALTER COLUMN gramatura TYPE VARCHAR(200)
    USING gramatura::text;
