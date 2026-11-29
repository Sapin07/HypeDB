from datetime import date

from psycopg import AsyncConnection

from app.models.atividades import (
    Atividade,
    AtividadeExtensao,
    AtividadeSetor,
    ChamadaAE,
    Evento,
    OferecimentoAEX,
    Projeto,
    Reuniao,
    StatusAtividade,
    SubtipoAtividade,
)
from app.services.crud import CrudService, insert_row, update_row, where
from app.services.db import execute, fetch_all, fetch_one


class AtividadeExtensaoService(CrudService[AtividadeExtensao]):
    table, model, pk = "atividade_extensao", AtividadeExtensao, ("id_ae",)


class ChamadaAEService(CrudService[ChamadaAE]):
    table, model, pk = "chamada_ae", ChamadaAE, ("id_chamada",)


SUBCLASSES: dict[SubtipoAtividade, tuple[str, type[Atividade]]] = {
    SubtipoAtividade.EVENTO: ("evento", Evento),
    SubtipoAtividade.REUNIAO: ("reuniao", Reuniao),
    SubtipoAtividade.ATIVIDADE_SETOR: ("atividade_setor", AtividadeSetor),
    SubtipoAtividade.PROJETO: ("projeto_area_estudos", Projeto),
    SubtipoAtividade.OFERECIMENTO_AEX: ("oferecimento_aex", OferecimentoAEX),
}
BASE_COLS = set(Atividade.model_fields) - {"id_atividade"}

# text[] para o psycopg devolver list[str] sem registrar o enum tipo_projeto
_TIPOS_PROJETO = (
    ", (SELECT coalesce(array_agg(pt.tipo::text), '{}') FROM projeto_tipo pt"
    " WHERE pt.id_atividade = a.id_atividade) AS tipo"
)


def _select(subtipo: SubtipoAtividade) -> str:
    tabela = SUBCLASSES[subtipo][0]  # vem do dict acima, não do usuário
    tipos = _TIPOS_PROJETO if subtipo == SubtipoAtividade.PROJETO else ""
    return f"SELECT s.*, a.*{tipos} FROM atividade a JOIN {tabela} s USING (id_atividade)"


def _split(data: dict) -> tuple[dict, dict]:
    base = {k: v for k, v in data.items() if k in BASE_COLS}
    sub = {k: v for k, v in data.items() if k not in BASE_COLS and k != "id_atividade"}
    return base, sub


async def _set_tipos(conn: AsyncConnection, id_atividade: int, tipos: list) -> None:
    await execute(conn, "DELETE FROM projeto_tipo WHERE id_atividade = %s", (id_atividade,))
    if tipos:
        await execute(
            conn,
            "INSERT INTO projeto_tipo SELECT %s, unnest(%s::tipo_projeto[])",
            (id_atividade, [str(t) for t in tipos]),
        )


class AtividadeService:
    """Não herda CrudService: get/create/update/search trabalham com a subclasse."""

    @staticmethod
    async def get(conn: AsyncConnection, id_atividade: int) -> Atividade | None:
        row = await fetch_one(conn, "SELECT subtipo FROM atividade WHERE id_atividade = %s", (id_atividade,))
        if not row:
            return None
        subtipo = SubtipoAtividade(row["subtipo"])
        return await fetch_one(
            conn, _select(subtipo) + " WHERE a.id_atividade = %s", (id_atividade,), SUBCLASSES[subtipo][1]
        )

    @staticmethod
    async def create(conn: AsyncConnection, data: dict) -> Atividade:
        subtipo = SubtipoAtividade(data["subtipo"])
        base, sub = _split(data)
        tipos = sub.pop("tipo", []) if subtipo == SubtipoAtividade.PROJETO else []
        async with conn.transaction():
            a = await insert_row(conn, "atividade", base)
            await insert_row(conn, SUBCLASSES[subtipo][0], {**sub, "id_atividade": a["id_atividade"]})
            await _set_tipos(conn, a["id_atividade"], tipos)
        return await AtividadeService.get(conn, a["id_atividade"])

    @staticmethod
    async def update(conn: AsyncConnection, id_atividade: int, data: dict) -> Atividade | None:
        atual = await AtividadeService.get(conn, id_atividade)
        if not atual:
            return None
        if data.get("subtipo", atual.subtipo) != atual.subtipo:
            raise ValueError("subtipo de atividade não pode ser alterado")
        base, sub = _split({k: v for k, v in data.items() if k != "subtipo"})
        tipos = sub.pop("tipo", None) if atual.subtipo == SubtipoAtividade.PROJETO else None
        pk = {"id_atividade": id_atividade}
        async with conn.transaction():
            if base:
                await update_row(conn, "atividade", base, pk)
            if sub:
                await update_row(conn, SUBCLASSES[atual.subtipo][0], sub, pk)
            if tipos is not None:
                await _set_tipos(conn, id_atividade, tipos)
        return await AtividadeService.get(conn, id_atividade)

    @staticmethod
    async def delete(conn: AsyncConnection, id_atividade: int) -> bool:
        """A subclasse cai junto (ON DELETE CASCADE)."""
        return await execute(conn, "DELETE FROM atividade WHERE id_atividade = %s", (id_atividade,)) > 0

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        subtipo: SubtipoAtividade | None = None,
        status: list[StatusAtividade] | None = None,
        de: date | None = None,
        ate: date | None = None,
        id_setor: int | None = None,
        q: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Atividade]:
        conds, params = [], []
        if status:
            conds.append("a.status = ANY(CAST(%s AS status_atividade[]))")
            params.append([str(x) for x in status])
        if de:
            conds.append("coalesce(a.data_fim, a.data_inicio) >= %s")
            params.append(de)
        if ate:
            conds.append("a.data_inicio <= %s")
            params.append(ate)
        if q:
            conds.append("(a.nome ILIKE %s OR a.descricao ILIKE %s)")
            params += [f"%{q}%"] * 2
        if id_setor:
            conds.append(
                "a.id_atividade IN (SELECT id_atividade FROM reuniao WHERE id_setor = %s"
                " UNION SELECT id_atividade FROM atividade_setor WHERE id_setor = %s)"
            )
            params += [id_setor] * 2

        if subtipo:
            subtipo = SubtipoAtividade(subtipo)
            query, model = _select(subtipo), SUBCLASSES[subtipo][1]
        else:
            query, model = "SELECT a.* FROM atividade a", Atividade
        query += where(conds) + " ORDER BY a.data_inicio DESC, a.id_atividade LIMIT %s OFFSET %s"
        return await fetch_all(conn, query, [*params, limit, offset], model)

    @staticmethod
    async def eventos_recentes(
        conn: AsyncConnection,
        *,
        de: date | None = None,
        ate: date | None = None,
        status: StatusAtividade | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict]:
        """Eventos do mais recente ao mais antigo, com participantes distintos separados em
        membros, colaboradores e externos (quem é os dois conta nos dois)."""
        params = dict(de=de, ate=ate, status=status, limit=limit, offset=offset)
        return await fetch_all(conn, _EVENTOS_RECENTES, params)

    @staticmethod
    async def impacto_aex(
        conn: AsyncConnection, *, de: date | None = None, ate: date | None = None, id_ae: int | None = None
    ) -> list[dict]:
        """Por oferecimento de AEX: feedbacks por faixa (>=7 positivo, 5-6 neutro, <=4 negativo),
        nota média, comunidade atendida (participantes não membros) e taxa de conclusão.
        Público = papel 'Participante' com inscrição não cancelada."""
        return await fetch_all(conn, _IMPACTO_AEX, dict(de=de, ate=ate, id_ae=id_ae))


# SQL das consultas acima

_EVENTOS_RECENTES = """
WITH eventos AS (
    SELECT a.id_atividade,
           a.nome,
           e.tipo_evento,
           e.capacidade,
           a.data_inicio,
           a.data_fim,
           a.status
    FROM evento e
    JOIN atividade a ON a.id_atividade = e.id_atividade
    WHERE (CAST(%(status)s AS status_atividade) IS NULL
           OR a.status = CAST(%(status)s AS status_atividade))
      AND (CAST(%(de)s AS date) IS NULL
           OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL
           OR a.data_inicio <= CAST(%(ate)s AS date))
),

participantes AS (
    -- Pessoas distintas com participação válida em cada evento
    SELECT DISTINCT p.id_atividade,
                    p.id_pessoa
    FROM participacao p
    JOIN eventos ev ON ev.id_atividade = p.id_atividade
    WHERE p.status NOT IN ('cancelado', 'desistente')
),

classificados AS (
    SELECT pt.id_atividade,
           pt.id_pessoa,
           EXISTS (SELECT 1 FROM membro m WHERE m.id_pessoa = pt.id_pessoa)      AS eh_membro,
           EXISTS (SELECT 1 FROM colaborador c WHERE c.id_pessoa = pt.id_pessoa) AS eh_colaborador
    FROM participantes pt
),

resumo AS (
    SELECT id_atividade,
           COUNT(*)                                                 AS participantes,
           COUNT(*) FILTER (WHERE eh_membro)                        AS membros,
           COUNT(*) FILTER (WHERE eh_colaborador)                   AS colaboradores,
           COUNT(*) FILTER (WHERE NOT eh_membro AND NOT eh_colaborador) AS externos
    FROM classificados
    GROUP BY id_atividade
)

SELECT ev.id_atividade,
       ev.nome,
       ev.tipo_evento,
       ev.capacidade,
       ev.data_inicio,
       ev.data_fim,
       ev.status,
       COALESCE(r.participantes, 0)  AS participantes,
       COALESCE(r.membros, 0)        AS membros,
       COALESCE(r.colaboradores, 0)  AS colaboradores,
       COALESCE(r.externos, 0)       AS externos
FROM eventos ev
LEFT JOIN resumo r ON r.id_atividade = ev.id_atividade
ORDER BY ev.data_inicio DESC, ev.id_atividade DESC
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
"""

_IMPACTO_AEX = """
WITH oferecimentos AS (
    -- Oferecimentos que passam nos filtros, com os dados da atividade e da AEX
    SELECT a.id_atividade,
           a.nome,
           a.data_inicio,
           a.data_fim,
           a.status,
           o.periodo,
           o.vagas,
           o.carga_horaria,
           ae.id_ae,
           ae.sigla,
           ae.nome AS nome_ae
    FROM oferecimento_aex o
    JOIN atividade a           ON a.id_atividade = o.id_atividade
    JOIN atividade_extensao ae ON ae.id_ae = o.id_ae
    WHERE (CAST(%(id_ae)s AS integer) IS NULL OR o.id_ae = CAST(%(id_ae)s AS integer))
      AND (CAST(%(de)s AS date) IS NULL OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL OR a.data_inicio <= CAST(%(ate)s AS date))
),

feedback_por_faixa AS (
    -- Feedbacks com nota, cada um com a sua faixa
    SELECT f.id_atividade,
           f.nota,
           CASE WHEN f.nota >= 7 THEN 'positivo'
                WHEN f.nota >= 5 THEN 'neutro'
                ELSE 'negativo'
           END AS faixa
    FROM feedback f
    WHERE f.nota IS NOT NULL
),

resumo_feedback AS (
    SELECT id_atividade,
           COUNT(*)                                   AS total_feedbacks,
           AVG(nota)                                  AS nota_media,
           COUNT(*) FILTER (WHERE faixa = 'positivo') AS positivos,
           COUNT(*) FILTER (WHERE faixa = 'neutro')   AS neutros,
           COUNT(*) FILTER (WHERE faixa = 'negativo') AS negativos
    FROM feedback_por_faixa
    GROUP BY id_atividade
),

inscritos AS (
    -- Uma linha por pessoa inscrita como Participante, o público do curso (inscrição não cancelada)
    SELECT p.id_atividade,
           p.id_pessoa,
           BOOL_OR(p.concluiu IS TRUE) AS concluiu,
           EXISTS (SELECT 1 FROM membro m WHERE m.id_pessoa = p.id_pessoa) AS eh_membro
    FROM participacao p
    JOIN papel pa ON pa.id_papel = p.id_papel
    WHERE lower(replace(pa.nome, ' ', '')) = 'participante'
      AND p.status <> 'cancelado'
    GROUP BY p.id_atividade, p.id_pessoa
),

resumo_inscritos AS (
    SELECT id_atividade,
           COUNT(*)                              AS participantes,
           COUNT(*) FILTER (WHERE NOT eh_membro) AS comunidade_atendida,
           COUNT(*) FILTER (WHERE concluiu)      AS concluintes
    FROM inscritos
    GROUP BY id_atividade
)

SELECT o.id_atividade,
       o.nome,
       o.id_ae,
       o.sigla,
       o.nome_ae,
       o.periodo,
       o.data_inicio,
       o.data_fim,
       o.status,
       o.vagas,
       CAST(o.carga_horaria AS double precision) AS carga_horaria,
       COALESCE(f.total_feedbacks, 0)            AS total_feedbacks,
       CAST(f.nota_media AS double precision)    AS nota_media,
       CAST(100.0 * f.positivos / NULLIF(f.total_feedbacks, 0) AS double precision) AS pct_positivo,
       CAST(100.0 * f.neutros   / NULLIF(f.total_feedbacks, 0) AS double precision) AS pct_neutro,
       CAST(100.0 * f.negativos / NULLIF(f.total_feedbacks, 0) AS double precision) AS pct_negativo,
       COALESCE(r.participantes, 0)              AS participantes,
       COALESCE(r.comunidade_atendida, 0)        AS comunidade_atendida,
       COALESCE(r.concluintes, 0)                AS concluintes,
       CAST(100.0 * r.concluintes / NULLIF(r.participantes, 0) AS double precision) AS pct_conclusao
FROM oferecimentos o
LEFT JOIN resumo_feedback f  ON f.id_atividade = o.id_atividade
LEFT JOIN resumo_inscritos r ON r.id_atividade = o.id_atividade
ORDER BY o.data_inicio DESC, o.id_atividade;
"""
