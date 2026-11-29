-- origem: app/services/posts.py :: PostService.metricas_por_atividade
WITH posts_filtrados AS (
    SELECT p.id_post,
           p.visualizacoes,
           p.curtidas,
           p.comentarios,
           p.compartilhamentos
    FROM post p
    WHERE (CAST(%(de)s AS date) IS NULL OR p.data_publicacao >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL OR p.data_publicacao <= CAST(%(ate)s AS date))
      AND (CAST(%(rede)s AS text) IS NULL
           OR lower(btrim(p.rede)) = lower(btrim(CAST(%(rede)s AS text))))
),

totais AS (
    SELECT pa.id_atividade,
           COUNT(*)                  AS posts,
           SUM(pf.visualizacoes)     AS visualizacoes,
           SUM(pf.curtidas)          AS curtidas,
           SUM(pf.comentarios)       AS comentarios,
           SUM(pf.compartilhamentos) AS compartilhamentos
    FROM posts_filtrados pf
    JOIN post_atividade pa ON pa.id_post = pf.id_post
    WHERE (CAST(%(id_atividade)s AS integer) IS NULL
           OR pa.id_atividade = CAST(%(id_atividade)s AS integer))
    GROUP BY pa.id_atividade
)

SELECT a.id_atividade,
       a.nome,
       a.subtipo,
       t.posts,
       t.visualizacoes,
       t.curtidas,
       t.comentarios,
       t.compartilhamentos,
       t.curtidas + t.comentarios + t.compartilhamentos AS engajamento,
       CAST(100.0 * (t.curtidas + t.comentarios + t.compartilhamentos) / NULLIF(t.visualizacoes, 0)
            AS double precision) AS taxa_engajamento_pct
FROM totais t
JOIN atividade a ON a.id_atividade = t.id_atividade
ORDER BY engajamento DESC, a.id_atividade;
