CREATE TABLE pessoa (
    id_pessoa        INTEGER GENERATED ALWAYS AS IDENTITY,
    nome             VARCHAR(150) NOT NULL,
    email            VARCHAR(150),
    telefone         VARCHAR(20),
    data_nascimento  DATE,
    curso            VARCHAR(100),
    instituicao      VARCHAR(100),
    cidade           VARCHAR(100),
    CONSTRAINT pk_pessoa PRIMARY KEY (id_pessoa),
    CONSTRAINT uq_pessoa_email UNIQUE (email)   -- varios NULL sao permitidos
);

CREATE TABLE membro (
    id_pessoa               INTEGER,
    nusp                    VARCHAR(10) NOT NULL,
    curso_graduacao         VARCHAR(100),
    ano_ingresso_graduacao  SMALLINT,
    discord                 VARCHAR(50),
    telegram                VARCHAR(50),
    nivel_formacao          VARCHAR(50),
    data_entrada            DATE NOT NULL,
    data_saida              DATE,
    motivo_saida            TEXT,
    status                  VARCHAR(10) NOT NULL DEFAULT 'ativo',
    CONSTRAINT pk_membro PRIMARY KEY (id_pessoa),
    CONSTRAINT fk_membro_pessoa FOREIGN KEY (id_pessoa)
        REFERENCES pessoa (id_pessoa) ON DELETE RESTRICT,
    CONSTRAINT uq_membro_nusp UNIQUE (nusp),
    CONSTRAINT ck_membro_status CHECK (status IN ('ativo', 'inativo', 'ex-membro')),
    CONSTRAINT ck_membro_datas CHECK (data_saida IS NULL OR data_saida >= data_entrada)  -- RN05
);

CREATE TABLE colaborador (
    id_pessoa             INTEGER,
    tipo_vinculo          VARCHAR(50),
    organizacao           VARCHAR(150),
    link_lattes_linkedin  TEXT,
    CONSTRAINT pk_colaborador PRIMARY KEY (id_pessoa),
    CONSTRAINT fk_colaborador_pessoa FOREIGN KEY (id_pessoa)
        REFERENCES pessoa (id_pessoa) ON DELETE RESTRICT
);

-- Pertence (Expertise 1,1 - Area 0,N)
CREATE TABLE area (
    id_area  INTEGER GENERATED ALWAYS AS IDENTITY,
    nome     VARCHAR(100) NOT NULL,
    CONSTRAINT pk_area PRIMARY KEY (id_area),
    CONSTRAINT uq_area_nome UNIQUE (nome)
);

CREATE TABLE expertise (
    id_expertise  INTEGER GENERATED ALWAYS AS IDENTITY,
    nome          VARCHAR(100) NOT NULL,
    id_area       INTEGER NOT NULL,
    CONSTRAINT pk_expertise PRIMARY KEY (id_expertise),
    CONSTRAINT uq_expertise_nome UNIQUE (nome),
    CONSTRAINT fk_expertise_area FOREIGN KEY (id_area)
        REFERENCES area (id_area) ON DELETE RESTRICT
);

-- Possui (N:N Pessoa-Expertise)
CREATE TABLE possui (
    id_pessoa     INTEGER,
    id_expertise  INTEGER,
    nivel         VARCHAR(30),
    CONSTRAINT pk_possui PRIMARY KEY (id_pessoa, id_expertise),
    CONSTRAINT fk_possui_pessoa FOREIGN KEY (id_pessoa)
        REFERENCES pessoa (id_pessoa) ON DELETE CASCADE,
    CONSTRAINT fk_possui_expertise FOREIGN KEY (id_expertise)
        REFERENCES expertise (id_expertise) ON DELETE RESTRICT
);

CREATE INDEX ix_expertise_area ON expertise (id_area);
CREATE INDEX ix_possui_expertise ON possui (id_expertise);