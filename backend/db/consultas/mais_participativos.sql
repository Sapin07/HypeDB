-- origem: app/services/participacoes.py :: ParticipacaoService.mais_participativos
WITH recorte AS (
    -- Atividades que passam nos filtros de atividade, tipo, setor e período
    SELECT a.id_atividade
    FROM atividade a
    WHERE (CAST(%(id_atividade)s AS integer) IS NULL
           OR a.id_atividade = CAST(%(id_atividade)s AS integer))
      AND (CAST(%(subtipo)s AS subtipo_atividade) IS NULL
           OR a.subtipo = CAST(%(subtipo)s AS subtipo_atividade))
      AND (CAST(%(id_setor)s AS integer) IS NULL
           OR EXISTS (SELECT 1
                      FROM reuniao r
                      WHERE r.id_atividade = a.id_atividade
                        AND r.id_setor = CAST(%(id_setor)s AS integer))
           OR EXISTS (SELECT 1
                      FROM atividade_setor s
                      WHERE s.id_atividade = a.id_atividade
                        AND s.id_setor = CAST(%(id_setor)s AS integer)))
      AND (CAST(%(de)s AS date) IS NULL
           OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL
           OR a.data_inicio <= CAST(%(ate)s AS date))
),

participacoes_validas AS (
    SELECT p.id_pessoa,
           p.id_atividade,
           p.presente,
           p.horas
    FROM participacao p
    JOIN recorte r ON r.id_atividade = p.id_atividade
    WHERE p.status NOT IN ('cancelado', 'desistente')
),

por_pessoa AS (
    SELECT id_pessoa,
           COUNT(DISTINCT id_atividade)                                 AS participacoes,
           COUNT(DISTINCT id_atividade) FILTER (WHERE presente IS TRUE) AS presencas,
           COALESCE(SUM(horas), 0)                                      AS horas
    FROM participacoes_validas
    GROUP BY id_pessoa
),

com_valor AS (
    -- valor é a métrica escolhida
    SELECT pp.id_pessoa,
           pe.nome,
           pp.participacoes,
           pp.presencas,
           pp.horas,
           CASE CAST(%(metrica)s AS text)
                WHEN 'presencas' THEN CAST(pp.presencas AS double precision)
                WHEN 'horas'     THEN CAST(pp.horas AS double precision)
                ELSE CAST(pp.participacoes AS double precision)
           END AS valor
    FROM por_pessoa pp
    JOIN pessoa pe ON pe.id_pessoa = pp.id_pessoa
    WHERE CASE CAST(%(categoria)s AS text)
              WHEN 'membro'      THEN EXISTS (SELECT 1 FROM membro m WHERE m.id_pessoa = pp.id_pessoa)
              WHEN 'colaborador' THEN EXISTS (SELECT 1 FROM colaborador c WHERE c.id_pessoa = pp.id_pessoa)
              WHEN 'externo'     THEN NOT EXISTS (SELECT 1 FROM membro m WHERE m.id_pessoa = pp.id_pessoa)
                                 AND NOT EXISTS (SELECT 1 FROM colaborador c WHERE c.id_pessoa = pp.id_pessoa)
              ELSE TRUE
          END
),

ranking AS (
    SELECT id_pessoa,
           nome,
           participacoes,
           presencas,
           horas,
           valor,
           RANK()       OVER (ORDER BY valor DESC)                  AS posicao,
           ROW_NUMBER() OVER (ORDER BY valor DESC, nome, id_pessoa) AS linha
    FROM com_valor
)

SELECT posicao,
       id_pessoa,
       nome,
       valor,
       participacoes,
       presencas,
       CAST(horas AS double precision) AS horas
FROM ranking
WHERE linha <= CAST(%(limite)s AS integer)
ORDER BY linha;
