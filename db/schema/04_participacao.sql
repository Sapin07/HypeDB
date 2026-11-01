CREATE TABLE papel (
    id_papel   INTEGER GENERATED ALWAYS AS IDENTITY,
    nome       VARCHAR(100) NOT NULL,
    descricao  TEXT,
    CONSTRAINT pk_papel PRIMARY KEY (id_papel),
    CONSTRAINT uq_papel_nome UNIQUE (nome)
);

CREATE TABLE participacao (
    id_participacao  INTEGER GENERATED ALWAYS AS IDENTITY,
    id_pessoa        INTEGER NOT NULL,
    id_atividade     INTEGER NOT NULL,
    id_papel         INTEGER NOT NULL,
    data_inscricao   DATE,
    status           VARCHAR(20) NOT NULL DEFAULT 'inscrito',
    presente         BOOLEAN,
    horas            NUMERIC(5,1),
    frequencia       NUMERIC(5,2),
    concluiu         BOOLEAN,
    CONSTRAINT pk_participacao PRIMARY KEY (id_participacao),
    CONSTRAINT uq_participacao UNIQUE (id_pessoa, id_atividade, id_papel),
    CONSTRAINT fk_participacao_pessoa FOREIGN KEY (id_pessoa)
        REFERENCES pessoa (id_pessoa) ON DELETE RESTRICT,
    CONSTRAINT fk_participacao_atividade FOREIGN KEY (id_atividade)
        REFERENCES atividade (id_atividade) ON DELETE RESTRICT,
    CONSTRAINT fk_participacao_papel FOREIGN KEY (id_papel)
        REFERENCES papel (id_papel) ON DELETE RESTRICT,
    CONSTRAINT ck_participacao_status CHECK (status IN
        ('inscrito', 'confirmado', 'concluido', 'desistente', 'cancelado')),
    CONSTRAINT ck_participacao_horas CHECK (horas IS NULL OR horas >= 0),
    CONSTRAINT ck_participacao_frequencia CHECK (frequencia IS NULL OR frequencia BETWEEN 0 AND 100)
);

CREATE INDEX ix_participacao_atividade ON participacao (id_atividade);
CREATE INDEX ix_participacao_papel ON participacao (id_papel);

CREATE FUNCTION fn_participacao_externos() RETURNS trigger AS $$
DECLARE
    v_tipo VARCHAR(30);
BEGIN
    IF NOT EXISTS (SELECT 1 FROM membro WHERE id_pessoa = NEW.id_pessoa) THEN
        SELECT tipo INTO v_tipo FROM atividade WHERE id_atividade = NEW.id_atividade;
        IF v_tipo NOT IN ('evento', 'oferecimento_aex') THEN
            RAISE EXCEPTION
                'Pessoa % nao e membro e so pode participar de eventos e oferecimentos de AEX (RN04)',
                NEW.id_pessoa;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_participacao_externos
    BEFORE INSERT OR UPDATE OF id_pessoa, id_atividade ON participacao
    FOR EACH ROW EXECUTE FUNCTION fn_participacao_externos();

CREATE TABLE certificado (
    id_certificado    INTEGER GENERATED ALWAYS AS IDENTITY,
    id_participacao   INTEGER NOT NULL,
    codigo_validacao  VARCHAR(40) NOT NULL,
    data_emissao      DATE NOT NULL DEFAULT CURRENT_DATE,
    carga_horaria     NUMERIC(5,1),
    CONSTRAINT pk_certificado PRIMARY KEY (id_certificado),
    CONSTRAINT uq_certificado_participacao UNIQUE (id_participacao),
    CONSTRAINT uq_certificado_codigo UNIQUE (codigo_validacao),
    CONSTRAINT fk_certificado_participacao FOREIGN KEY (id_participacao)
        REFERENCES participacao (id_participacao) ON DELETE RESTRICT,
    CONSTRAINT ck_certificado_carga CHECK (carga_horaria IS NULL OR carga_horaria >= 0)
);

-- Avalia (Feedback 1,1 - Oferecimento 0,N)
CREATE TABLE feedback (
    id_feedback        INTEGER GENERATED ALWAYS AS IDENTITY,
    id_oferecimento    INTEGER NOT NULL,
    id_pessoa          INTEGER,
    data               DATE NOT NULL DEFAULT CURRENT_DATE,
    nota               SMALLINT, -- supondo nota maxima sendo 10
    comentario         TEXT,
    origem             VARCHAR(50),
    CONSTRAINT pk_feedback PRIMARY KEY (id_feedback),
    CONSTRAINT fk_feedback_oferecimento FOREIGN KEY (id_oferecimento)
        REFERENCES oferecimento_aex (id_atividade) ON DELETE RESTRICT,
    CONSTRAINT fk_feedback_pessoa FOREIGN KEY (id_pessoa)
        REFERENCES pessoa (id_pessoa) ON DELETE SET NULL,
    CONSTRAINT ck_feedback_nota CHECK (nota IS NULL OR nota BETWEEN 0 AND 10)
);

CREATE INDEX ix_feedback_oferecimento ON feedback (id_oferecimento);
CREATE INDEX ix_feedback_pessoa ON feedback (id_pessoa);