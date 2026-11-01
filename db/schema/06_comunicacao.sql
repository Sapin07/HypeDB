CREATE TABLE parceiro (
    id_parceiro  INTEGER GENERATED ALWAYS AS IDENTITY,
    nome         VARCHAR(150) NOT NULL,
    tipo         VARCHAR(50),
    contato      VARCHAR(150),
    CONSTRAINT pk_parceiro PRIMARY KEY (id_parceiro),
    CONSTRAINT uq_parceiro_nome UNIQUE (nome)
);

CREATE TABLE post (
    id_post           INTEGER GENERATED ALWAYS AS IDENTITY,
    url               TEXT NOT NULL,
    rede              VARCHAR(30) NOT NULL,
    data_publicacao   DATE NOT NULL,
    atualizado_em     TIMESTAMP,
    visualizacoes     INTEGER NOT NULL DEFAULT 0,
    curtidas          INTEGER NOT NULL DEFAULT 0,
    comentarios       INTEGER NOT NULL DEFAULT 0,
    compartilhamentos INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT pk_post PRIMARY KEY (id_post),
    CONSTRAINT uq_post_url UNIQUE (url),
    CONSTRAINT ck_post_metricas CHECK (
        visualizacoes >= 0 AND curtidas >= 0 AND comentarios >= 0 AND compartilhamentos >= 0)
);

-- Divulga (N:N Post - Atividade)
CREATE TABLE divulga (
    id_post       INTEGER,
    id_atividade  INTEGER,
    CONSTRAINT pk_divulga PRIMARY KEY (id_post, id_atividade),
    CONSTRAINT fk_divulga_post FOREIGN KEY (id_post)
        REFERENCES post (id_post) ON DELETE CASCADE,
    CONSTRAINT fk_divulga_atividade FOREIGN KEY (id_atividade)
        REFERENCES atividade (id_atividade) ON DELETE CASCADE
);

-- Apoia (N:N Parceiro - Atividade)
CREATE TABLE apoia (
    id_parceiro   INTEGER,
    id_atividade  INTEGER,
    CONSTRAINT pk_apoia PRIMARY KEY (id_parceiro, id_atividade),
    CONSTRAINT fk_apoia_parceiro FOREIGN KEY (id_parceiro)
        REFERENCES parceiro (id_parceiro) ON DELETE CASCADE,
    CONSTRAINT fk_apoia_atividade FOREIGN KEY (id_atividade)
        REFERENCES atividade (id_atividade) ON DELETE CASCADE
);

-- Origem (Lancamento 0,1 - Parceiro 0,N)
CREATE TABLE lancamento (
    id_lancamento  INTEGER GENERATED ALWAYS AS IDENTITY,
    id_parceiro    INTEGER,
    tipo           VARCHAR(10) NOT NULL,
    valor          NUMERIC(12,2) NOT NULL,
    data           DATE NOT NULL,
    categoria      VARCHAR(50),
    descricao      TEXT,
    CONSTRAINT pk_lancamento PRIMARY KEY (id_lancamento),
    CONSTRAINT fk_lancamento_parceiro FOREIGN KEY (id_parceiro)
        REFERENCES parceiro (id_parceiro) ON DELETE SET NULL,
    CONSTRAINT ck_lancamento_tipo CHECK (tipo IN ('receita', 'despesa')),
    CONSTRAINT ck_lancamento_valor CHECK (valor > 0)
);

CREATE INDEX ix_divulga_atividade ON divulga (id_atividade);
CREATE INDEX ix_apoia_atividade ON apoia (id_atividade);
CREATE INDEX ix_lancamento_parceiro ON lancamento (id_parceiro);
CREATE INDEX ix_lancamento_data ON lancamento (data);