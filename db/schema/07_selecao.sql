CREATE TABLE processo_seletivo (
    id_processo  INTEGER GENERATED ALWAYS AS IDENTITY,
    edicao       VARCHAR(20) NOT NULL,
    data_inicio  DATE NOT NULL,
    data_fim     DATE, 
    vagas        INTEGER,
    CONSTRAINT pk_processo_seletivo PRIMARY KEY (id_processo),
    CONSTRAINT uq_processo_seletivo_edicao UNIQUE (edicao),
    CONSTRAINT ck_processo_datas CHECK (data_fim IS NULL OR data_fim >= data_inicio),
    CONSTRAINT ck_processo_vagas CHECK (vagas IS NULL OR vagas >= 0)
);

CREATE TABLE candidatura (
    id_pessoa    INTEGER,
    id_processo  INTEGER,
    etapa        VARCHAR(50),
    status       VARCHAR(20) NOT NULL DEFAULT 'analise',
    data         DATE NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT pk_candidatura PRIMARY KEY (id_pessoa, id_processo),
    CONSTRAINT fk_candidatura_pessoa FOREIGN KEY (id_pessoa)
        REFERENCES pessoa (id_pessoa) ON DELETE CASCADE,
    CONSTRAINT fk_candidatura_processo FOREIGN KEY (id_processo)
        REFERENCES processo_seletivo (id_processo) ON DELETE RESTRICT,
    CONSTRAINT ck_candidatura_status CHECK (status IN
        ('analise', 'aprovado', 'reprovado', 'desistente'))
);

CREATE INDEX ix_candidatura_processo ON candidatura (id_processo);