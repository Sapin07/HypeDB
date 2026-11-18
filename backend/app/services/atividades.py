"""Atividade + subclasses (RN03: disjunta e total).

A subclasse é escolhida por `subtipo` e gravada na mesma transação que `atividade`.
Leituras devolvem o model da subclasse (Evento, Projeto, ...).
"""
from datetime import date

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
from psycopg import AsyncConnection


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
        status: StatusAtividade | None = None,
        de: date | None = None,
        ate: date | None = None,
        id_setor: int | None = None,
        q: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Atividade]:
        conds, params = [], []
        if status:
            conds.append("a.status = %s")
            params.append(status)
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
