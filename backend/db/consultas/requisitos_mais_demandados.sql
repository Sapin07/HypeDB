-- origem: app/services/requisitos.py :: RequisitoService.mais_demandados
WITH exigencias AS (
    -- Exigências das atividades que passam nos filtros
    SELECT ar.id_requisito,
           ar.id_atividade,
           ar.nivel,
           ar.obrigatorio
    FROM atividade_requisito ar
    JOIN atividade a ON a.id_atividade = ar.id_atividade
    WHERE (CAST(%(subtipo)s AS subtipo_atividade) IS NULL
           OR a.subtipo = CAST(%(subtipo)s AS subtipo_atividade))
      AND (CAST(%(de)s AS date) IS NULL
           OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL
           OR a.data_inicio <= CAST(%(ate)s AS date))
),

por_requisito AS (
    SELECT id_requisito,
           COUNT(DISTINCT id_atividade)                  AS atividades,
           COUNT(DISTINCT id_atividade) FILTER (WHERE obrigatorio) AS obrigatorias,
           AVG(nivel)                                    AS nivel_medio
    FROM exigencias
    GROUP BY id_requisito
),

ranking AS (
    SELECT r.id_requisito,
           r.nome,
           pr.atividades,
           pr.obrigatorias,
           pr.nivel_medio,
           RANK()       OVER (ORDER BY pr.atividades DESC, pr.obrigatorias DESC)                  AS posicao,
           ROW_NUMBER() OVER (ORDER BY pr.atividades DESC, pr.obrigatorias DESC, r.nome, r.id_requisito) AS linha
    FROM por_requisito pr
    JOIN requisito r ON r.id_requisito = pr.id_requisito
)

SELECT posicao,
       id_requisito,
       nome,
       atividades,
       obrigatorias,
       CAST(nivel_medio AS double precision) AS nivel_medio
FROM ranking
WHERE linha <= CAST(%(limite)s AS integer)
ORDER BY linha;
