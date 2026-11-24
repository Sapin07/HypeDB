-- RC08 - Dashboard de redes sociais: visualizações e engajamento por mês de publicação e rede
-- Objetivo : série mensal das métricas dos posts, uma linha por mês e rede (formato longo, que o
--            front pivota para desenhar uma linha por rede).
-- Parâmetros (todos opcionais; NULL = sem filtro):
--   de, ate      : período sobre post.data_publicacao (inclusivo).
--   rede         : uma rede, sem diferenciar maiúsculas, minúsculas e espaços nas pontas.
--   id_atividade : só os posts que divulgam essa atividade.
-- Tabelas  : post, post_atividade.
-- Regras   : o mês vem de data_publicacao no formato AAAA-MM; post sem data não aparece aqui.
--            Meses sem posts não geram linha (o front completa a série, se quiser).
--            Engajamento = curtidas + comentários + compartilhamentos.

WITH posts_filtrados AS (
    SELECT to_char(p.data_publicacao, 'YYYY-MM') AS mes,
           lower(btrim(p.rede))                  AS rede,
           p.visualizacoes,
           p.curtidas,
           p.comentarios,
           p.compartilhamentos
    FROM post p
    WHERE p.data_publicacao IS NOT NULL
      AND (CAST(%(de)s AS date) IS NULL OR p.data_publicacao >= CAST(%(de)s AS date))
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
    SELECT mes,
           rede,
           COUNT(*)                  AS posts,
           SUM(visualizacoes)        AS visualizacoes,
           SUM(curtidas)             AS curtidas,
           SUM(comentarios)          AS comentarios,
           SUM(compartilhamentos)    AS compartilhamentos
    FROM posts_filtrados
    GROUP BY mes, rede
)

SELECT mes,
       rede,
       posts,
       visualizacoes,
       curtidas,
       comentarios,
       compartilhamentos,
       curtidas + comentarios + compartilhamentos AS engajamento
FROM totais
ORDER BY mes, rede;
