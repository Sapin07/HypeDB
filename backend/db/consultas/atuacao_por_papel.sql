-- origem: app/services/participacoes.py :: ParticipacaoService.atuacao_por_papel
WITH recorte AS (
    -- Atividades que cruzam o período
    SELECT a.id_atividade
    FROM atividade a
    WHERE (CAST(%(de)s AS date) IS NULL
           OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL
           OR a.data_inicio <= CAST(%(ate)s AS date))
),

participacoes_validas AS (
    SELECT p.id_papel,
           p.id_pessoa,
           p.id_atividade,
           p.horas
    FROM participacao p
    JOIN recorte r ON r.id_atividade = p.id_atividade
    WHERE p.status NOT IN ('cancelado', 'desistente')
      AND (CAST(%(id_papel)s AS integer) IS NULL
           OR p.id_papel = CAST(%(id_papel)s AS integer))
),

por_pessoa_e_papel AS (
    SELECT pv.id_papel,
           pv.id_pessoa,
           COUNT(DISTINCT pv.id_atividade) AS participacoes,
           COALESCE(SUM(pv.horas), 0)      AS horas
    FROM participacoes_validas pv
    GROUP BY pv.id_papel, pv.id_pessoa
),

com_chave AS (
    -- chave maior significa "mais à frente" no sentido pedido
    SELECT pp.id_papel,
           pa.nome AS papel,
           pp.id_pessoa,
           pe.nome,
           pp.participacoes,
           pp.horas,
           CASE WHEN CAST(%(ordem)s AS text) = 'menos'
                THEN -pp.participacoes
                ELSE pp.participacoes
           END AS chave
    FROM por_pessoa_e_papel pp
    JOIN papel pa  ON pa.id_papel = pp.id_papel
    JOIN pessoa pe ON pe.id_pessoa = pp.id_pessoa
),

ranking AS (
    SELECT id_papel,
           papel,
           id_pessoa,
           nome,
           participacoes,
           horas,
           RANK()       OVER (PARTITION BY id_papel ORDER BY chave DESC)                  AS posicao,
           ROW_NUMBER() OVER (PARTITION BY id_papel ORDER BY chave DESC, nome, id_pessoa) AS linha
    FROM com_chave
)

SELECT id_papel,
       papel,
       posicao,
       id_pessoa,
       nome,
       participacoes,
       CAST(horas AS double precision) AS horas
FROM ranking
WHERE linha <= CAST(%(limite)s AS integer)
ORDER BY id_papel, linha;
