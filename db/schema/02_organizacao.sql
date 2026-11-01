CREATE EXTENSION IF NOT EXISTS btree_gist;  -- necessario para o EXCLUDE abaixo

CREATE TABLE setor (
    id_setor   INTEGER GENERATED ALWAYS AS IDENTITY,
    nome       VARCHAR(100) NOT NULL,
    descricao  TEXT,
    CONSTRAINT pk_setor PRIMARY KEY (id_setor),
    CONSTRAINT uq_setor_nome UNIQUE (nome)
);

CREATE TABLE cargo (
    id_cargo  INTEGER GENERATED ALWAYS AS IDENTITY,
    nome      VARCHAR(100) NOT NULL,    -- Diretor, Supervisor e futuros outros quem sabe
    CONSTRAINT pk_cargo PRIMARY KEY (id_cargo),
    CONSTRAINT uq_cargo_nome UNIQUE (nome)
);

CREATE TABLE ocupa (
    id_pessoa    INTEGER,
    id_setor     INTEGER,
    data_inicio  DATE,
    id_cargo     INTEGER NOT NULL,
    data_fim     DATE,
    CONSTRAINT pk_ocupa PRIMARY KEY (id_pessoa, id_setor, data_inicio),
    CONSTRAINT fk_ocupa_membro FOREIGN KEY (id_pessoa)
        REFERENCES membro (id_pessoa) ON DELETE RESTRICT,
    CONSTRAINT fk_ocupa_setor FOREIGN KEY (id_setor)
        REFERENCES setor (id_setor) ON DELETE RESTRICT,
    CONSTRAINT fk_ocupa_cargo FOREIGN KEY (id_cargo)
        REFERENCES cargo (id_cargo) ON DELETE RESTRICT,
    CONSTRAINT ck_ocupa_datas CHECK (data_fim IS NULL OR data_fim >= data_inicio),
    CONSTRAINT ex_ocupa_sem_sobreposicao EXCLUDE USING gist (
        id_pessoa WITH =,
        id_setor  WITH =,
        daterange(data_inicio, data_fim, '[]') WITH &&
    )
);

CREATE INDEX ix_ocupa_setor ON ocupa (id_setor);
CREATE INDEX ix_ocupa_cargo ON ocupa (id_cargo);

CREATE FUNCTION fn_ocupa_um_diretor_ativo() RETURNS trigger AS $$
BEGIN
    IF NEW.data_fim IS NULL
       AND (SELECT nome FROM cargo WHERE id_cargo = NEW.id_cargo) = 'Diretor'
       AND EXISTS (
            SELECT 1
            FROM ocupa o
            JOIN cargo c ON c.id_cargo = o.id_cargo
            WHERE o.id_setor = NEW.id_setor
              AND c.nome = 'Diretor'
              AND o.data_fim IS NULL
              AND NOT (o.id_pessoa = NEW.id_pessoa AND o.data_inicio = NEW.data_inicio)
       ) THEN
        RAISE EXCEPTION 'O setor % ja possui um Diretor ativo (RN01)', NEW.id_setor;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_ocupa_um_diretor_ativo
    BEFORE INSERT OR UPDATE ON ocupa
    FOR EACH ROW EXECUTE FUNCTION fn_ocupa_um_diretor_ativo();

CREATE VIEW vw_setor_sem_diretor AS
SELECT s.id_setor, s.nome
FROM setor s
WHERE NOT EXISTS (
    SELECT 1
    FROM ocupa o
    JOIN cargo c ON c.id_cargo = o.id_cargo
    WHERE o.id_setor = s.id_setor
      AND c.nome = 'Diretor'
      AND o.data_fim IS NULL
);