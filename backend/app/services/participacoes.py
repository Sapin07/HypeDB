from datetime import date
from typing import Literal

from psycopg import AsyncConnection

from app.models.atividades import SubtipoAtividade
from app.models.participacoes import Certificado, Papel, Participacao
from app.services.crud import CrudService
from app.services.db import fetch_all


class PapelService(CrudService[Papel]):
    table, model, pk = "papel", Papel, ("id_papel",)


class ParticipacaoService(CrudService[Participacao]):
    table, model, pk = "participacao", Participacao, ("id_participacao",)

    @staticmethod
    async def historico_pessoa(
        conn: AsyncConnection,
        id_pessoa: int,
        *,
        subtipo: SubtipoAtividade | None = None,
        id_papel: int | None = None,
        de: date | None = None,
        ate: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        """Todas as participações da pessoa (inclusive canceladas), atividade mais recente primeiro."""
        params = dict(id_pessoa=id_pessoa, subtipo=subtipo, id_papel=id_papel, de=de, ate=ate, limit=limit, offset=offset)
        return await fetch_all(conn, _HISTORICO_PESSOA, params)

    @staticmethod
    async def mais_participativos(
        conn: AsyncConnection,
        *,
        id_atividade: int | None = None,
        subtipo: SubtipoAtividade | None = None,
        id_setor: int | None = None,
        de: date | None = None,
        ate: date | None = None,
        metrica: Literal["participacoes", "presencas", "horas"] = "participacoes",
        categoria: Literal["membro", "colaborador", "externo"] | None = None,
        limite: int = 10,
    ) -> list[dict]:
        """Ranking de quem mais participou. `valor` é a métrica escolhida"""
        params = dict(id_atividade=id_atividade, subtipo=subtipo, id_setor=id_setor, de=de, ate=ate, metrica=metrica,
                      categoria=categoria, limite=limite)
        return await fetch_all(conn, _MAIS_PARTICIPATIVOS, params)

    @staticmethod
    async def menos_participativos(
        conn: AsyncConnection,
        de: date,
        ate: date,
        *,
        rede: str | None = None,
        criterio: Literal["participacoes", "impacto"] = "participacoes",
        limite: int = 10,
    ) -> list[dict]:
        """Membros do período que menos participaram ou impactaram (engajamento dos posts das suas atividades)."""
        params = dict(de=de, ate=ate, rede=rede, criterio=criterio, limite=limite)
        return await fetch_all(conn, _MENOS_PARTICIPATIVOS, params)

    @staticmethod
    async def atuacao_por_papel(
        conn: AsyncConnection,
        *,
        de: date | None = None,
        ate: date | None = None,
        id_papel: int | None = None,
        ordem: Literal["mais", "menos"] = "mais",
        limite: int = 5,
    ) -> list[dict]:
        """Por papel, as pessoas mais (ou menos) atuantes em atividades distintas; `limite` é por papel."""
        params = dict(de=de, ate=ate, id_papel=id_papel, ordem=ordem, limite=limite)
        return await fetch_all(conn, _ATUACAO_POR_PAPEL, params)

    @staticmethod
    async def participantes_atividade(
        conn: AsyncConnection, id_atividade: int, *, limit: int = 100, offset: int = 0
    ) -> list[dict]:
        """Participações da atividade (todos os status), com papel e categoria da pessoa:
        membro, colaborador, membro_e_colaborador ou externo."""
        params = dict(id_atividade=id_atividade, limit=limit, offset=offset)
        return await fetch_all(conn, _PARTICIPANTES_ATIVIDADE, params)


class CertificadoService(CrudService[Certificado]):
    table, model, pk = "certificado", Certificado, ("id_certificado",)


# SQL das consultas acima

_HISTORICO_PESSOA = """
SELECT p.id_participacao,
       a.id_atividade,
       a.nome                                  AS atividade,
       a.subtipo,
       a.data_inicio,
       a.data_fim,
       a.status                                AS status_atividade,
       p.id_papel,
       pa.nome                                 AS papel,
       p.status,
       p.data_inscricao,
       p.presente,
       CAST(p.horas AS double precision)       AS horas,
       CAST(p.frequencia AS double precision)  AS frequencia,
       p.concluiu
FROM participacao p
JOIN atividade a ON a.id_atividade = p.id_atividade
JOIN papel pa    ON pa.id_papel = p.id_papel
WHERE p.id_pessoa = CAST(%(id_pessoa)s AS integer)
  AND (CAST(%(subtipo)s AS subtipo_atividade) IS NULL
       OR a.subtipo = CAST(%(subtipo)s AS subtipo_atividade))
  AND (CAST(%(id_papel)s AS integer) IS NULL
       OR p.id_papel = CAST(%(id_papel)s AS integer))
  AND (CAST(%(de)s AS date) IS NULL
       OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
  AND (CAST(%(ate)s AS date) IS NULL
       OR a.data_inicio <= CAST(%(ate)s AS date))
ORDER BY a.data_inicio DESC, p.id_participacao
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
"""

_MAIS_PARTICIPATIVOS = """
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
"""

_MENOS_PARTICIPATIVOS = """
WITH universo AS (
    -- Membros que pertenciam ao Hype em algum momento do período
    SELECT m.id_pessoa
    FROM membro m
    WHERE m.data_entrada <= CAST(%(ate)s AS date)
      AND (m.data_saida IS NULL OR m.data_saida >= CAST(%(de)s AS date))
),

recorte AS (
    -- Atividades do período e, se pedida uma rede, divulgadas por algum post dela
    SELECT a.id_atividade
    FROM atividade a
    WHERE COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date)
      AND a.data_inicio <= CAST(%(ate)s AS date)
      AND (CAST(%(rede)s AS text) IS NULL
           OR EXISTS (SELECT 1
                      FROM post_atividade pa
                      JOIN post p ON p.id_post = pa.id_post
                      WHERE pa.id_atividade = a.id_atividade
                        AND lower(btrim(p.rede)) = lower(btrim(CAST(%(rede)s AS text)))))
),

atividades_do_membro AS (
    -- Atividades distintas em que o membro tem participação válida no recorte
    SELECT DISTINCT p.id_pessoa,
                    p.id_atividade
    FROM participacao p
    JOIN universo u ON u.id_pessoa = p.id_pessoa
    JOIN recorte r  ON r.id_atividade = p.id_atividade
    WHERE p.status NOT IN ('cancelado', 'desistente')
),

posts_do_membro AS (
    -- Posts distintos que divulgam essas atividades (só os da rede, se pedida): um por pessoa
    SELECT DISTINCT am.id_pessoa,
                    p.id_post,
                    p.curtidas + p.comentarios + p.compartilhamentos AS engajamento
    FROM atividades_do_membro am
    JOIN post_atividade pa ON pa.id_atividade = am.id_atividade
    JOIN post p            ON p.id_post = pa.id_post
    WHERE CAST(%(rede)s AS text) IS NULL
       OR lower(btrim(p.rede)) = lower(btrim(CAST(%(rede)s AS text)))
),

totais AS (
    SELECT u.id_pessoa,
           (SELECT COUNT(*)
            FROM atividades_do_membro am
            WHERE am.id_pessoa = u.id_pessoa)                   AS participacoes,
           (SELECT COUNT(*)
            FROM posts_do_membro pm
            WHERE pm.id_pessoa = u.id_pessoa)                   AS posts_distintos,
           (SELECT COALESCE(SUM(pm.engajamento), 0)
            FROM posts_do_membro pm
            WHERE pm.id_pessoa = u.id_pessoa)                   AS impacto
    FROM universo u
),

com_chaves AS (
    SELECT t.id_pessoa,
           pe.nome,
           t.participacoes,
           t.posts_distintos,
           t.impacto,
           CASE WHEN CAST(%(criterio)s AS text) = 'impacto' THEN t.impacto       ELSE t.participacoes END AS chave1,
           CASE WHEN CAST(%(criterio)s AS text) = 'impacto' THEN t.participacoes ELSE t.impacto       END AS chave2
    FROM totais t
    JOIN pessoa pe ON pe.id_pessoa = t.id_pessoa
),

ranking AS (
    SELECT id_pessoa,
           nome,
           participacoes,
           posts_distintos,
           impacto,
           RANK()       OVER (ORDER BY chave1, chave2)                  AS posicao,
           ROW_NUMBER() OVER (ORDER BY chave1, chave2, nome, id_pessoa) AS linha
    FROM com_chaves
)

SELECT posicao,
       id_pessoa,
       nome,
       participacoes,
       posts_distintos,
       impacto
FROM ranking
WHERE linha <= CAST(%(limite)s AS integer)
ORDER BY linha;
"""

_ATUACAO_POR_PAPEL = """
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
"""

_PARTICIPANTES_ATIVIDADE = """
SELECT p.id_participacao,
       p.data_inscricao,
       pe.id_pessoa,
       pe.nome,
       pe.email,
       CASE WHEN m.id_pessoa IS NOT NULL AND c.id_pessoa IS NOT NULL THEN 'membro_e_colaborador'
            WHEN m.id_pessoa IS NOT NULL                              THEN 'membro'
            WHEN c.id_pessoa IS NOT NULL                              THEN 'colaborador'
            ELSE 'externo'
       END                                     AS categoria,
       p.id_papel,
       pa.nome                                 AS papel,
       p.status,
       p.presente,
       CAST(p.horas AS double precision)       AS horas,
       CAST(p.frequencia AS double precision)  AS frequencia,
       p.concluiu
FROM participacao p
JOIN pessoa pe        ON pe.id_pessoa = p.id_pessoa
JOIN papel pa         ON pa.id_papel = p.id_papel
LEFT JOIN membro m    ON m.id_pessoa = pe.id_pessoa
LEFT JOIN colaborador c ON c.id_pessoa = pe.id_pessoa
WHERE p.id_atividade = CAST(%(id_atividade)s AS integer)
ORDER BY pe.nome, pe.id_pessoa, p.id_papel
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
"""
