CREATE TABLE atividade_extensao (
    id_ae  INTEGER GENERATED ALWAYS AS IDENTITY,
    nome   VARCHAR(150) NOT NULL,
    sigla  VARCHAR(20)  NOT NULL,
    CONSTRAINT pk_atividade_extensao PRIMARY KEY (id_ae),
    CONSTRAINT uq_atividade_extensao_sigla UNIQUE (sigla)
);

-- Chamada da Area de Estudos (ex: 2026.1).
CREATE TABLE chamada_ae (
    id_chamada   INTEGER GENERATED ALWAYS AS IDENTITY,
    periodo      VARCHAR(10) NOT NULL,
    data_inicio  DATE NOT NULL,
    data_fim     DATE,
    CONSTRAINT pk_chamada_ae PRIMARY KEY (id_chamada),
    CONSTRAINT uq_chamada_ae_periodo UNIQUE (periodo),
    CONSTRAINT ck_chamada_ae_datas CHECK (data_fim IS NULL OR data_fim >= data_inicio)
);

CREATE TABLE atividade (
    id_atividade  INTEGER GENERATED ALWAYS AS IDENTITY,
    nome          VARCHAR(150) NOT NULL,
    descricao     TEXT,
    data_inicio   DATE,
    data_fim      DATE,
    status        VARCHAR(20) NOT NULL DEFAULT 'planejada',
    tipo          VARCHAR(30) NOT NULL,
    CONSTRAINT pk_atividade PRIMARY KEY (id_atividade),
    CONSTRAINT uq_atividade_id_tipo UNIQUE (id_atividade, tipo),
    CONSTRAINT ck_atividade_tipo CHECK (tipo IN
        ('evento', 'reuniao', 'atividade_setor', 'projeto_area_estudos', 'oferecimento_aex')),
    CONSTRAINT ck_atividade_status CHECK (status IN
        ('planejada', 'em_andamento', 'concluida', 'cancelada')),
    CONSTRAINT ck_atividade_datas CHECK (data_fim IS NULL OR data_inicio IS NULL OR data_fim >= data_inicio)
);

CREATE TABLE evento (
    id_atividade  INTEGER,
    tipo          VARCHAR(30) NOT NULL DEFAULT 'evento',
    tipo_evento   VARCHAR(50),
    capacidade    INTEGER,
    CONSTRAINT pk_evento PRIMARY KEY (id_atividade),
    CONSTRAINT ck_evento_tipo CHECK (tipo = 'evento'),
    CONSTRAINT fk_evento_atividade FOREIGN KEY (id_atividade, tipo)
        REFERENCES atividade (id_atividade, tipo) ON DELETE CASCADE,
    CONSTRAINT ck_evento_capacidade CHECK (capacidade IS NULL OR capacidade > 0)
);

-- Realiza (Setor 0,N - Reuniao 0,1) pois a reuniao pode (ou nao) ser de um setor.
CREATE TABLE reuniao (
    id_atividade  INTEGER,
    tipo          VARCHAR(30) NOT NULL DEFAULT 'reuniao',
    pauta         TEXT,
    link_ata      TEXT,
    id_setor      INTEGER,
    CONSTRAINT pk_reuniao PRIMARY KEY (id_atividade),
    CONSTRAINT ck_reuniao_tipo CHECK (tipo = 'reuniao'),
    CONSTRAINT fk_reuniao_atividade FOREIGN KEY (id_atividade, tipo)
        REFERENCES atividade (id_atividade, tipo) ON DELETE CASCADE,
    CONSTRAINT fk_reuniao_setor FOREIGN KEY (id_setor)
        REFERENCES setor (id_setor) ON DELETE RESTRICT
);

CREATE TABLE atividade_setor (
    id_atividade  INTEGER,
    tipo          VARCHAR(30) NOT NULL DEFAULT 'atividade_setor',
    tipo_atividade VARCHAR(50),
    id_setor      INTEGER NOT NULL,
    CONSTRAINT pk_atividade_setor PRIMARY KEY (id_atividade),
    CONSTRAINT ck_atividade_setor_tipo CHECK (tipo = 'atividade_setor'),
    CONSTRAINT fk_atividade_setor_atividade FOREIGN KEY (id_atividade, tipo)
        REFERENCES atividade (id_atividade, tipo) ON DELETE CASCADE,
    CONSTRAINT fk_atividade_setor_setor FOREIGN KEY (id_setor)
        REFERENCES setor (id_setor) ON DELETE RESTRICT
);

-- AssociaSe (Projeto 0,1 - Chamada 0,N)
CREATE TABLE projeto_area_estudos (
    id_atividade  INTEGER,
    tipo          VARCHAR(30) NOT NULL DEFAULT 'projeto_area_estudos',
    min_membros   SMALLINT,
    max_membros   SMALLINT,
    id_chamada    INTEGER,
    CONSTRAINT pk_projeto_area_estudos PRIMARY KEY (id_atividade),
    CONSTRAINT ck_projeto_tipo CHECK (tipo = 'projeto_area_estudos'),
    CONSTRAINT fk_projeto_atividade FOREIGN KEY (id_atividade, tipo)
        REFERENCES atividade (id_atividade, tipo) ON DELETE CASCADE,
    CONSTRAINT fk_projeto_chamada FOREIGN KEY (id_chamada)
        REFERENCES chamada_ae (id_chamada) ON DELETE RESTRICT,
    CONSTRAINT ck_projeto_membros CHECK (
        (min_membros IS NULL OR min_membros >= 1)
        AND (min_membros IS NULL OR max_membros IS NULL OR min_membros <= max_membros))
);

-- Atributo multivalorado de ProjetoAreaDeEstudos.
CREATE TABLE projeto_tipo (
    id_atividade  INTEGER,
    tipo          VARCHAR(20),
    CONSTRAINT pk_projeto_tipo PRIMARY KEY (id_atividade, tipo),
    CONSTRAINT fk_projeto_tipo_projeto FOREIGN KEY (id_atividade)
        REFERENCES projeto_area_estudos (id_atividade) ON DELETE CASCADE,
    CONSTRAINT ck_projeto_tipo_valor CHECK (tipo IN ('artigo', 'documentacao', 'pratico', 'evento'))
);

-- Oferece (AtividadeExtensao 0,N - Oferecimento 1,1).
CREATE TABLE oferecimento_aex (
    id_atividade   INTEGER,
    tipo           VARCHAR(30) NOT NULL DEFAULT 'oferecimento_aex',
    periodo        VARCHAR(10),
    vagas          INTEGER,
    carga_horaria  NUMERIC(5,1),
    id_ae          INTEGER NOT NULL,
    CONSTRAINT pk_oferecimento_aex PRIMARY KEY (id_atividade),
    CONSTRAINT ck_oferecimento_tipo CHECK (tipo = 'oferecimento_aex'),
    CONSTRAINT fk_oferecimento_atividade FOREIGN KEY (id_atividade, tipo)
        REFERENCES atividade (id_atividade, tipo) ON DELETE CASCADE,
    CONSTRAINT fk_oferecimento_ae FOREIGN KEY (id_ae)
        REFERENCES atividade_extensao (id_ae) ON DELETE RESTRICT,
    CONSTRAINT ck_oferecimento_vagas CHECK (vagas IS NULL OR vagas >= 0),
    CONSTRAINT ck_oferecimento_carga CHECK (carga_horaria IS NULL OR carga_horaria >= 0)
);

-- Exige (N:N Atividade - Requisito)
CREATE TABLE requisito (
    id_requisito  INTEGER GENERATED ALWAYS AS IDENTITY,
    nome          VARCHAR(100) NOT NULL,
    descricao     TEXT,
    CONSTRAINT pk_requisito PRIMARY KEY (id_requisito),
    CONSTRAINT uq_requisito_nome UNIQUE (nome)
);

CREATE TABLE exige (
    id_atividade  INTEGER,
    id_requisito  INTEGER,
    nivel         VARCHAR(30),
    obrigatorio   BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT pk_exige PRIMARY KEY (id_atividade, id_requisito),
    CONSTRAINT fk_exige_atividade FOREIGN KEY (id_atividade)
        REFERENCES atividade (id_atividade) ON DELETE CASCADE,
    CONSTRAINT fk_exige_requisito FOREIGN KEY (id_requisito)
        REFERENCES requisito (id_requisito) ON DELETE RESTRICT
);

CREATE INDEX ix_reuniao_setor ON reuniao (id_setor);
CREATE INDEX ix_atividade_setor_setor ON atividade_setor (id_setor);
CREATE INDEX ix_projeto_chamada ON projeto_area_estudos (id_chamada);
CREATE INDEX ix_oferecimento_ae ON oferecimento_aex (id_ae);
CREATE INDEX ix_exige_requisito ON exige (id_requisito);