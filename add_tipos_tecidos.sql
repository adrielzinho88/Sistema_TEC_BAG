-- Script SQL para criar a tabela tipos_tecidos
-- Execute este script no seu banco de dados SQL Server se estiver usando esse SGBD

IF NOT EXISTS (SELECT 1 FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'tipos_tecidos')
BEGIN
    CREATE TABLE tipos_tecidos (
        id INT PRIMARY KEY IDENTITY(1,1),
        nome VARCHAR(100) NOT NULL UNIQUE,
        codigo VARCHAR(20) NOT NULL UNIQUE,
        descricao TEXT,
        categoria VARCHAR(50),
        gramatura_minima NUMERIC(8, 2),
        gramatura_maxima NUMERIC(8, 2),
        largura_nominal NUMERIC(6, 3),
        ativo BIT DEFAULT 1,
        criado_em DATETIME DEFAULT GETDATE(),
        atualizado_em DATETIME DEFAULT GETDATE()
    );
    
    PRINT 'Tabela tipos_tecidos criada com sucesso!';
END
ELSE
BEGIN
    PRINT 'Tabela tipos_tecidos já existe!';
END

-- Inserir dados padrão
IF NOT EXISTS (SELECT 1 FROM tipos_tecidos WHERE codigo = 'CORPO_90')
BEGIN
    INSERT INTO tipos_tecidos (nome, codigo, categoria, descricao, gramatura_minima, gramatura_maxima, largura_nominal, ativo)
    VALUES 
        ('CORPO 90', 'CORPO_90', 'CORPO', 'Tecido Corpo 90X90', 160, 200, 1.5, 1),
        ('CORPO 100', 'CORPO_100', 'CORPO', 'Tecido Corpo 100X100', 160, 200, 1.5, 1),
        ('FUNDO 90', 'FUNDO_90', 'FUNDO', 'Tecido Fundo 90X90', 160, 200, 1.5, 1),
        ('FUNDO 100', 'FUNDO_100', 'FUNDO', 'Tecido Fundo 100X100', 160, 200, 1.5, 1),
        ('PAINEL', 'PAINEL', 'PAINEL', 'Tecido Painel', 190, 240, 1.5, 1);
    
    PRINT 'Dados padrão de tipos de tecidos inseridos!';
END
ELSE
BEGIN
    PRINT 'Dados de tipos de tecidos já existem!';
END
