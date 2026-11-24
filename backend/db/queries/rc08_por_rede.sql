-- RC08 - Dashboard de redes sociais: visualizações e engajamento por rede
-- Objetivo : somar as métricas dos posts de cada rede (youtube, instagram, linkedin...).
-- Parâmetros (todos opcionais; NULL = sem filtro):
--   de, ate      : período sobre post.data_publicacao (inclusivo). Post sem data sai com qualquer
--                  filtro de data e entra quando não há filtro.
--   rede         : uma rede, sem diferenciar maiúsculas, minúsculas e espaços nas pontas.
--   id_atividade : só os posts que divulgam essa atividade.
-- Tabelas  : post, post_atividade.
-- Regras   : a rede é normalizada com lower(btrim()), então Instagram e instagram são a mesma.
--            Engajamento = curtidas + comentários + compartilhamentos. A taxa de engajamento é o
--            engajamento sobre as visualizações, de 0 a 100, e é nula sem visualizações.
--            Um post que divulga várias atividades conta uma vez por rede.

WITH posts_filtrados AS (
    SELECT lower(btrim(p.rede)) AS rede,
           p.visualizacoes,
           p.curtidas,
           p.comentarios,
           p.compartilhamentos
    FROM post p
    WHERE (CAST(%(de)s AS date) IS NULL OR p.data_publicacao >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL OR p.data_publicacao <= CAST(%(ate)s AS date))
      AND (CAST(%(rede)s AS text) IS NULL
           OR lower(btrim(p.rede)) = lower(btrim(CAST(%(rede)s AS text))))
      AND (CAST(%(id_atividade)s AS integer) IS NULL
           OR EXISTS (SELECT 1
                      FROM post_atividade pa
                      WHERE pa.id_post = p.id_post
                        AND pa.id_atividade = CAST(%(id_atividade)s AS integer)))
),

totais AS (
    SELECT rede,
           COUNT(*)                  AS posts,
           SUM(visualizacoes)        AS visualizacoes,
           SUM(curtidas)             AS curtidas,
           SUM(comentarios)          AS comentarios,
           SUM(compartilhamentos)    AS compartilhamentos
    FROM posts_filtrados
    GROUP BY rede
)

SELECT rede,
       posts,
       visualizacoes,
       curtidas,
       comentarios,
       compartilhamentos,
       curtidas + comentarios + compartilhamentos AS engajamento,
       CAST(100.0 * (curtidas + comentarios + compartilhamentos) / NULLIF(visualizacoes, 0)
            AS double precision) AS taxa_engajamento_pct
FROM totais
ORDER BY engajamento DESC, rede;
