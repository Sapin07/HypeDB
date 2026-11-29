-- origem: app/services/tarefas.py :: TarefaService.carga_membros
WITH membros AS (
    SELECT m.id_pessoa,
           pe.nome
    FROM membro m
    JOIN pessoa pe ON pe.id_pessoa = m.id_pessoa
    WHERE m.status = 'ativo'
      AND (CAST(%(id_setor)s AS integer) IS NULL
           OR EXISTS (SELECT 1
                      FROM ocupa o
                      WHERE o.id_membro = m.id_pessoa
                        AND o.id_setor = CAST(%(id_setor)s AS integer)
                        AND o.data_fim IS NULL))
),

projetos AS (
    -- Projetos ainda não encerrados em que o membro está inscrito
    SELECT p.id_pessoa,
           COUNT(DISTINCT p.id_atividade) AS projetos
    FROM participacao p
    JOIN atividade a ON a.id_atividade = p.id_atividade
    WHERE a.subtipo = 'PROJETO'
      AND a.status IN ('planejada', 'em_andamento')
      AND p.status NOT IN ('cancelado', 'desistente')
    GROUP BY p.id_pessoa
),

tarefas AS (
    SELECT id_membro AS id_pessoa,
           COUNT(*) FILTER (WHERE status <> 'concluida')                          AS abertas,
           COUNT(*) FILTER (WHERE status <> 'concluida' AND prazo < CURRENT_DATE) AS atrasadas,
           COUNT(*) FILTER (WHERE status = 'concluida'
                              AND (CAST(%(de)s AS date) IS NULL OR data_conclusao >= CAST(%(de)s AS date))
                              AND (CAST(%(ate)s AS date) IS NULL OR data_conclusao <= CAST(%(ate)s AS date)))
                                                                                  AS concluidas
    FROM tarefa
    WHERE id_membro IS NOT NULL
    GROUP BY id_membro
)

SELECT m.id_pessoa,
       m.nome,
       (SELECT string_agg(s.nome, ', ' ORDER BY s.nome)
        FROM ocupa o
        JOIN setor s ON s.id_setor = o.id_setor
        WHERE o.id_membro = m.id_pessoa
          AND o.data_fim IS NULL)          AS setores,
       COALESCE(pr.projetos, 0)            AS projetos,
       COALESCE(t.abertas, 0)              AS abertas,
       COALESCE(t.atrasadas, 0)            AS atrasadas,
       COALESCE(t.concluidas, 0)           AS concluidas
FROM membros m
LEFT JOIN projetos pr ON pr.id_pessoa = m.id_pessoa
LEFT JOIN tarefas t   ON t.id_pessoa = m.id_pessoa
ORDER BY atrasadas DESC, abertas DESC, m.nome;
