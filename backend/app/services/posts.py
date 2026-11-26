from datetime import date

from psycopg import AsyncConnection

from app.models.posts import Post, PostAtividade
from app.services.crud import CrudService, periodo
from app.services.db import fetch_all


def _filtros(de, ate, rede, id_atividade) -> dict:
    return dict(de=de, ate=ate, rede=rede, id_atividade=id_atividade)


class PostService(CrudService[Post]):
    table, model, pk = "post", Post, ("id_post",)

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        rede: str | None = None,
        id_atividade: int | None = None,
        de: date | None = None,
        ate: date | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Post]:
        extra, params = periodo("data_publicacao", de, ate)
        if id_atividade:
            extra.append("id_post IN (SELECT id_post FROM post_atividade WHERE id_atividade = %s)")
            params.append(id_atividade)
        return await PostService.list(
            conn, extra=extra, params=params, rede=rede, order_by="data_publicacao", desc=True, limit=limit, offset=offset
        )

    @staticmethod
    async def metricas_por_rede(
        conn: AsyncConnection, *, de: date | None = None, ate: date | None = None,
        rede: str | None = None, id_atividade: int | None = None,
    ) -> list[dict]:
        """Totais por rede (em minúsculas); cada post conta uma vez."""
        return await fetch_all(conn, _METRICAS_POR_REDE, _filtros(de, ate, rede, id_atividade))

    @staticmethod
    async def metricas_por_mes(
        conn: AsyncConnection, *, de: date | None = None, ate: date | None = None,
        rede: str | None = None, id_atividade: int | None = None,
    ) -> list[dict]:
        """Série mensal ('YYYY-MM') por rede; meses sem posts e posts sem data não aparecem."""
        return await fetch_all(conn, _METRICAS_POR_MES, _filtros(de, ate, rede, id_atividade))

    @staticmethod
    async def metricas_por_atividade(
        conn: AsyncConnection, *, de: date | None = None, ate: date | None = None,
        rede: str | None = None, id_atividade: int | None = None,
    ) -> list[dict]:
        """Totais dos posts de cada atividade; post com N atividades entra em todas (a soma não é o total)."""
        return await fetch_all(conn, _METRICAS_POR_ATIVIDADE, _filtros(de, ate, rede, id_atividade))

    @staticmethod
    async def top_posts(
        conn: AsyncConnection, *, de: date | None = None, ate: date | None = None,
        rede: str | None = None, id_atividade: int | None = None, limite: int = 5,
    ) -> list[dict]:
        """Posts com mais engajamento, com a lista de atividades que cada um divulga."""
        return await fetch_all(conn, _TOP_POSTS, {**_filtros(de, ate, rede, id_atividade), "limite": limite})


class PostAtividadeService(CrudService[PostAtividade]):
    table, model, pk = "post_atividade", PostAtividade, ("id_post", "id_atividade")


# SQL das consultas acima

_METRICAS_POR_REDE = """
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
"""

_METRICAS_POR_MES = """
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
"""

_METRICAS_POR_ATIVIDADE = """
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
"""

_TOP_POSTS = """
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
"""
