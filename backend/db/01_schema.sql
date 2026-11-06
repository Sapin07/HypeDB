CREATE EXTENSION IF NOT EXISTS btree_gist;   -- p/ EXCLUDE em Ocupa (RN01)

CREATE TYPE status_membro      AS ENUM ('ativo', 'inativo', 'ex-membro');
CREATE TYPE subtipo_atividade  AS ENUM ('EVENTO', 'REUNIAO', 'ATIVIDADE_SETOR', 'PROJETO', 'OFERECIMENTO_AEX');
CREATE TYPE status_atividade   AS ENUM ('planejada', 'em_andamento', 'concluida', 'cancelada');
CREATE TYPE status_participacao AS ENUM ('inscrito', 'confirmado', 'concluido', 'desistente', 'cancelado');
CREATE TYPE status_tarefa      AS ENUM ('a_fazer', 'em_andamento', 'concluida');
CREATE TYPE tipo_projeto       AS ENUM ('artigo', 'documentacao', 'pratico', 'evento');
CREATE TYPE tipo_lancamento    AS ENUM ('receita', 'despesa');
CREATE TYPE etapa_selecao      AS ENUM ('case_iniciante', 'case_avancado');
CREATE TYPE status_candidatura AS ENUM ('inscrito', 'aprovado', 'reprovado', 'desistente');


CREATE TABLE pessoa (
    id_pessoa       INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome            TEXT NOT NULL,
    email           TEXT UNIQUE,
    telefone        TEXT,
    data_nascimento DATE,
    escolaridade    TEXT, -- tirei no lugar de curso para evitar redundância
    instituicao     TEXT,
    cidade          TEXT
);

CREATE TABLE membro (
    id_pessoa               INT PRIMARY KEY REFERENCES pessoa(id_pessoa) ON DELETE CASCADE,
    nusp                    TEXT UNIQUE,
    curso_graduacao         TEXT,
    ano_ingresso_graduacao  SMALLINT,
    discord                 TEXT,
    telegram                TEXT,
    nivel_formacao          TEXT,
    data_entrada            DATE NOT NULL,
    data_saida              DATE,
    motivo_saida            TEXT,
    status                  status_membro NOT NULL DEFAULT 'ativo',
    CONSTRAINT ck_membro_datas   CHECK (data_saida IS NULL OR data_saida >= data_entrada),
    CONSTRAINT ck_membro_status  CHECK ((status = 'ex-membro') = (data_saida IS NOT NULL))
);

CREATE TABLE colaborador (
    id_pessoa           INT PRIMARY KEY REFERENCES pessoa(id_pessoa) ON DELETE CASCADE,
    tipo_vinculo        TEXT,
    organizacao         TEXT,
    link_lattes_linkedin TEXT
);

-- #####################################################################
-- Expertise / Area
-- #####################################################################
CREATE TABLE area (
    id_area INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome    TEXT NOT NULL UNIQUE
);

CREATE TABLE expertise (
    id_expertise INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome         TEXT NOT NULL UNIQUE,
    id_area      INT NOT NULL REFERENCES area(id_area)
);

-- (N:N)
CREATE TABLE pessoa_expertise (
    id_pessoa    INT NOT NULL REFERENCES pessoa(id_pessoa) ON DELETE CASCADE,
    id_expertise INT NOT NULL REFERENCES expertise(id_expertise),
    nivel        SMALLINT,
    PRIMARY KEY (id_pessoa, id_expertise)
);

-- #####################################################################
-- Setor, Cargo, Papel
-- #####################################################################
CREATE TABLE setor (
    id_setor  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome      TEXT NOT NULL UNIQUE,
    descricao TEXT
);

-- ATENÇÃO: o seed deve inserir 'Diretor' PRIMEIRO (id_cargo = 1); o índice
-- parcial uq_ocupa_diretor_ativo abaixo depende disso.
CREATE TABLE cargo (
    id_cargo INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome     TEXT NOT NULL UNIQUE
);

CREATE TABLE papel (
    id_papel  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome      TEXT NOT NULL UNIQUE,
    descricao TEXT
);

-- Ocupa (histórico tbm)
CREATE TABLE ocupa (
    id_membro   INT  NOT NULL REFERENCES membro(id_pessoa),
    id_setor    INT  NOT NULL REFERENCES setor(id_setor),
    id_cargo    INT  NOT NULL REFERENCES cargo(id_cargo),
    data_inicio DATE NOT NULL,
    data_fim    DATE,
    PRIMARY KEY (id_membro, id_setor, data_inicio),
    CONSTRAINT ck_ocupa_datas CHECK (data_fim IS NULL OR data_fim >= data_inicio),
    
    CONSTRAINT ex_ocupa_sem_sobreposicao EXCLUDE USING gist (
        id_membro WITH =,
        id_setor  WITH =,
        daterange(data_inicio, data_fim, '[]') WITH &&
    )
);
-- RN01: no máximo um Diretor ativo por setor ("exatamente um" fica na aplicação)
CREATE UNIQUE INDEX uq_ocupa_diretor_ativo
    ON ocupa (id_setor) WHERE id_cargo = 1 AND data_fim IS NULL;

-- 
-- #####################################################################
-- Atividade e subclasses (disjunta e total: RN03)
-- Disjunção: a subclasse referencia (id_atividade, subtipo) e fixa o seu
-- subtipo via CHECK; assim uma atividade só cabe em UMA subclasse.
-- Totalidade: a aplicação insere atividade + subclasse na mesma transação.
-- 
-- #####################################################################
CREATE TABLE atividade (
    id_atividade INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    subtipo      subtipo_atividade NOT NULL,
    nome         TEXT NOT NULL,
    descricao    TEXT,
    data_inicio  DATE NOT NULL,
    data_fim     DATE,
    status       status_atividade NOT NULL DEFAULT 'planejada',
    CONSTRAINT ck_atividade_datas CHECK (data_fim IS NULL OR data_fim >= data_inicio),
    CONSTRAINT uq_atividade_subtipo UNIQUE (id_atividade, subtipo)
);

CREATE TABLE evento (
    id_atividade INT PRIMARY KEY,
    subtipo      subtipo_atividade NOT NULL DEFAULT 'EVENTO' CHECK (subtipo = 'EVENTO'),
    tipo_evento  TEXT,
    capacidade   INT CHECK (capacidade IS NULL OR capacidade > 0),
    FOREIGN KEY (id_atividade, subtipo) REFERENCES atividade (id_atividade, subtipo) ON DELETE CASCADE
);

CREATE TABLE reuniao (
    id_atividade INT PRIMARY KEY,
    subtipo      subtipo_atividade NOT NULL DEFAULT 'REUNIAO' CHECK (subtipo = 'REUNIAO'),
    pauta        TEXT,
    link_ata     TEXT,
    id_setor     INT REFERENCES setor(id_setor), -- NULL = RG
    FOREIGN KEY (id_atividade, subtipo) REFERENCES atividade (id_atividade, subtipo) ON DELETE CASCADE
);

CREATE TABLE atividade_setor (
    id_atividade INT PRIMARY KEY,
    subtipo      subtipo_atividade NOT NULL DEFAULT 'ATIVIDADE_SETOR' CHECK (subtipo = 'ATIVIDADE_SETOR'),
    tipo         TEXT,
    id_setor     INT NOT NULL REFERENCES setor(id_setor),
    FOREIGN KEY (id_atividade, subtipo) REFERENCES atividade (id_atividade, subtipo) ON DELETE CASCADE
);

CREATE TABLE chamada_ae (
    id_chamada  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    periodo     TEXT NOT NULL UNIQUE, -- tipo 2026.1
    data_inicio DATE,
    data_fim    DATE,
    CONSTRAINT ck_chamada_datas CHECK (data_fim IS NULL OR data_inicio IS NULL OR data_fim >= data_inicio)
);

CREATE TABLE projeto_area_estudos (
    id_atividade INT PRIMARY KEY,
    subtipo      subtipo_atividade NOT NULL DEFAULT 'PROJETO' CHECK (subtipo = 'PROJETO'),
    min_membros  SMALLINT CHECK (min_membros IS NULL OR min_membros > 0),
    max_membros  SMALLINT,
    id_chamada   INT REFERENCES chamada_ae(id_chamada),
    CONSTRAINT ck_projeto_membros CHECK (max_membros IS NULL OR min_membros IS NULL OR max_membros >= min_membros),
    FOREIGN KEY (id_atividade, subtipo) REFERENCES atividade (id_atividade, subtipo) ON DELETE CASCADE
);

-- tipo multivalorado
CREATE TABLE projeto_tipo (
    id_atividade INT NOT NULL REFERENCES projeto_area_estudos(id_atividade) ON DELETE CASCADE,
    tipo         tipo_projeto NOT NULL,
    PRIMARY KEY (id_atividade, tipo)
);

CREATE TABLE atividade_extensao (
    id_ae INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome  TEXT NOT NULL,
    sigla TEXT NOT NULL UNIQUE
);

CREATE TABLE oferecimento_aex (
    id_atividade  INT PRIMARY KEY,
    subtipo       subtipo_atividade NOT NULL DEFAULT 'OFERECIMENTO_AEX' CHECK (subtipo = 'OFERECIMENTO_AEX'),
    periodo       TEXT, -- talvez redundante
    vagas         INT CHECK (vagas IS NULL OR vagas > 0),
    carga_horaria NUMERIC(6,2) CHECK (carga_horaria IS NULL OR carga_horaria > 0),
    id_ae         INT NOT NULL REFERENCES atividade_extensao(id_ae),
    FOREIGN KEY (id_atividade, subtipo) REFERENCES atividade (id_atividade, subtipo) ON DELETE CASCADE
);

CREATE TABLE feedback (
    id_feedback  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_atividade INT NOT NULL REFERENCES oferecimento_aex(id_atividade),
    data         DATE NOT NULL DEFAULT CURRENT_DATE,
    nota         SMALLINT CHECK (nota IS NULL OR nota BETWEEN 0 AND 10),
    comentario   TEXT,
    origem       TEXT
);

-- #####################################################################
-- Participação e Certificado
-- #####################################################################
CREATE TABLE participacao (
    id_participacao INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_pessoa       INT NOT NULL REFERENCES pessoa(id_pessoa),
    id_atividade    INT NOT NULL REFERENCES atividade(id_atividade),
    id_papel        INT NOT NULL REFERENCES papel(id_papel),
    data_inscricao  DATE NOT NULL DEFAULT CURRENT_DATE,
    status          status_participacao NOT NULL DEFAULT 'inscrito',
    presente        BOOLEAN,
    horas           NUMERIC(6,2) CHECK (horas IS NULL OR horas >= 0),
    frequencia      NUMERIC(5,2) CHECK (frequencia IS NULL OR frequencia BETWEEN 0 AND 100), -- relativo
    concluiu        BOOLEAN,
    CONSTRAINT uq_participacao UNIQUE (id_pessoa, id_atividade, id_papel)
);

CREATE TABLE certificado (
    id_certificado   INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_participacao  INT NOT NULL UNIQUE REFERENCES participacao(id_participacao),
    codigo_validacao TEXT NOT NULL UNIQUE,
    data_emissao     DATE NOT NULL DEFAULT CURRENT_DATE,
    carga_horaria    NUMERIC(6,2) CHECK (carga_horaria IS NULL OR carga_horaria >= 0)
);

-- RN04: quem não é membro só participa de Evento e Oferecimento de AEX
CREATE FUNCTION fn_rn04_participacao() RETURNS trigger AS $$
DECLARE
    v_subtipo subtipo_atividade;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM membro WHERE id_pessoa = NEW.id_pessoa) THEN
        SELECT subtipo INTO v_subtipo FROM atividade WHERE id_atividade = NEW.id_atividade;
        IF v_subtipo NOT IN ('EVENTO', 'OFERECIMENTO_AEX') THEN
            RAISE EXCEPTION 'RN04: pessoa % não é membro e só pode participar de Evento ou Oferecimento de AEX (atividade % é %)',
                NEW.id_pessoa, NEW.id_atividade, v_subtipo;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_rn04_participacao
    BEFORE INSERT OR UPDATE OF id_pessoa, id_atividade ON participacao
    FOR EACH ROW EXECUTE FUNCTION fn_rn04_participacao();

-- #####################################################################
-- Requisitos, Tarefas
-- #####################################################################
CREATE TABLE requisito (
    id_requisito INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome         TEXT NOT NULL UNIQUE,
    descricao    TEXT
);


-- (N:N)
CREATE TABLE atividade_requisito (
    id_atividade INT NOT NULL REFERENCES atividade(id_atividade) ON DELETE CASCADE,
    id_requisito INT NOT NULL REFERENCES requisito(id_requisito),
    nivel        SMALLINT,
    obrigatorio  BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (id_atividade, id_requisito)
);

CREATE TABLE tarefa (
    id_tarefa      INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_atividade   INT NOT NULL REFERENCES projeto_area_estudos(id_atividade) ON DELETE CASCADE,
    id_membro      INT REFERENCES membro(id_pessoa),
    titulo         TEXT NOT NULL,
    prazo          DATE,
    data_conclusao DATE,
    status         status_tarefa NOT NULL DEFAULT 'a_fazer',
    CONSTRAINT ck_tarefa_status CHECK ((status = 'concluida') = (data_conclusao IS NOT NULL))
);

-- #####################################################################
-- Divulgação (Post) e Parcerias
-- #####################################################################
CREATE TABLE post (
    id_post          INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    url              TEXT,
    rede             TEXT NOT NULL,
    data_publicacao  DATE,
    atualizado_em    TIMESTAMPTZ,
    visualizacoes    INT NOT NULL DEFAULT 0 CHECK (visualizacoes >= 0),
    curtidas         INT NOT NULL DEFAULT 0 CHECK (curtidas >= 0),
    comentarios      INT NOT NULL DEFAULT 0 CHECK (comentarios >= 0),
    compartilhamentos INT NOT NULL DEFAULT 0 CHECK (compartilhamentos >= 0)
);

-- (N:N)
CREATE TABLE post_atividade (
    id_post      INT NOT NULL REFERENCES post(id_post) ON DELETE CASCADE,
    id_atividade INT NOT NULL REFERENCES atividade(id_atividade) ON DELETE CASCADE,
    PRIMARY KEY (id_post, id_atividade)
);

CREATE TABLE parceiro (
    id_parceiro INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome        TEXT NOT NULL,
    tipo        TEXT,
    contato     TEXT
);

-- (N:N)
CREATE TABLE parceiro_atividade (
    id_parceiro  INT NOT NULL REFERENCES parceiro(id_parceiro) ON DELETE CASCADE,
    id_atividade INT NOT NULL REFERENCES atividade(id_atividade) ON DELETE CASCADE,
    PRIMARY KEY (id_parceiro, id_atividade)
);

CREATE TABLE lancamento (
    id_lancamento INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_parceiro   INT REFERENCES parceiro(id_parceiro),
    tipo          tipo_lancamento NOT NULL,
    valor         NUMERIC(12,2) NOT NULL CHECK (valor >= 0),
    data          DATE NOT NULL,
    categoria     TEXT,
    descricao     TEXT
);

-- #####################################################################
-- Processo Seletivo
-- #####################################################################

CREATE TABLE processo_seletivo (
    id_processo INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    edicao      TEXT NOT NULL UNIQUE,
    data_inicio DATE,
    data_fim    DATE,
    vagas       INT CHECK (vagas IS NULL OR vagas >= 0),
    CONSTRAINT ck_processo_datas CHECK (data_fim IS NULL OR data_inicio IS NULL OR data_fim >= data_inicio)
);

-- (N:N)
CREATE TABLE candidata_se (
    id_pessoa   INT NOT NULL REFERENCES pessoa(id_pessoa) ON DELETE CASCADE,
    id_processo INT NOT NULL REFERENCES processo_seletivo(id_processo) ON DELETE CASCADE,
    etapa       etapa_selecao NOT NULL,
    status      status_candidatura NOT NULL DEFAULT 'inscrito',
    data        DATE NOT NULL DEFAULT CURRENT_DATE,
    PRIMARY KEY (id_pessoa, id_processo, etapa)
);
