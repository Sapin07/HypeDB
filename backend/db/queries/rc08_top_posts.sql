-- RC08 - Dashboard de redes sociais: posts de melhor desempenho
-- Objetivo : os posts com mais engajamento, com a rede, as métricas e as atividades divulgadas.
-- Parâmetros:
--   de, ate      : (opcionais) período sobre post.data_publicacao (inclusivo).
--   rede         : (opcional) uma rede, sem diferenciar maiúsculas, minúsculas e espaços nas pontas.
--   id_atividade : (opcional) só os posts que divulgam essa atividade.
--   limite       : quantos posts devolver (obrigatório; o padrão 5 vem do model de parâmetros).
-- Tabelas  : post, post_atividade, atividade.
-- Regras   : ordem por engajamento, depois visualizações e depois id_post, todos decrescentes nos
--            dois primeiros. Engajamento = curtidas + comentários + compartilhamentos. A lista
--            atividades traz todas as atividades que o post divulga (não só a filtrada) e é vazia
--            para um post sem atividade. A taxa é nula sem visualizações.

WITH posts_filtrados AS (
    SELECT p.id_post,
           p.url,
           lower(btrim(p.rede)) AS rede,
           p.data_publicacao,
           p.visualizacoes,
           p.curtidas,
           p.comentarios,
           p.compartilhamentos,
           p.curtidas + p.comentarios + p.compartilhamentos AS engajamento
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
)

SELECT pf.id_post,
       pf.url,
       pf.rede,
       pf.data_publicacao,
       pf.visualizacoes,
       pf.curtidas,
       pf.comentarios,
       pf.compartilhamentos,
       pf.engajamento,
       CAST(100.0 * pf.engajamento / NULLIF(pf.visualizacoes, 0) AS double precision) AS taxa_engajamento_pct,
       COALESCE((SELECT array_agg(a.nome ORDER BY a.id_atividade)
                 FROM post_atividade pa
                 JOIN atividade a ON a.id_atividade = pa.id_atividade
                 WHERE pa.id_post = pf.id_post),
                CAST('{}' AS text[])) AS atividades
FROM posts_filtrados pf
ORDER BY pf.engajamento DESC, pf.visualizacoes DESC, pf.id_post
LIMIT CAST(%(limite)s AS integer);
