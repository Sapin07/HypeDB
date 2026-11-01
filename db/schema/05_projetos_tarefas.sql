CREATE TABLE tarefa (
    id_tarefa       INTEGER GENERATED ALWAYS AS IDENTITY,
    id_projeto      INTEGER NOT NULL,
    id_membro       INTEGER,
    titulo          VARCHAR(150) NOT NULL,
    prazo           DATE,
    data_conclusao  DATE,
    status          VARCHAR(20) NOT NULL DEFAULT 'pendente',
    CONSTRAINT pk_tarefa PRIMARY KEY (id_tarefa),
    CONSTRAINT fk_tarefa_projeto FOREIGN KEY (id_projeto)
        REFERENCES projeto_area_estudos (id_atividade) ON DELETE CASCADE,
    CONSTRAINT fk_tarefa_membro FOREIGN KEY (id_membro)
        REFERENCES membro (id_pessoa) ON DELETE SET NULL,
    CONSTRAINT ck_tarefa_status CHECK (status IN
        ('pendente', 'em_andamento', 'concluida', 'cancelada'))
);

CREATE INDEX ix_tarefa_projeto ON tarefa (id_projeto);
CREATE INDEX ix_tarefa_membro ON tarefa (id_membro);
