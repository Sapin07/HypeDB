from datetime import date
from decimal import Decimal

from psycopg import AsyncConnection

from app.models.parceiros import Lancamento, Parceiro, ParceiroAtividade, TipoLancamento
from app.services.crud import CrudService, periodo, where
from app.services.db import fetch_one


class ParceiroService(CrudService[Parceiro]):
    table, model, pk = "parceiro", Parceiro, ("id_parceiro",)


class ParceiroAtividadeService(CrudService[ParceiroAtividade]):
    table, model, pk = "parceiro_atividade", ParceiroAtividade, ("id_parceiro", "id_atividade")


class LancamentoService(CrudService[Lancamento]):
    table, model, pk = "lancamento", Lancamento, ("id_lancamento",)

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        tipo: TipoLancamento | None = None,
        de: date | None = None,
        ate: date | None = None,
        id_parceiro: int | None = None,
        categoria: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Lancamento]:
        extra, params = periodo("data", de, ate)
        return await LancamentoService.list(
            conn,
            extra=extra,
            params=params,
            tipo=tipo,
            id_parceiro=id_parceiro,
            categoria=categoria,
            order_by="data",
            desc=True,
            limit=limit,
            offset=offset,
        )

    @staticmethod
    async def saldo(conn: AsyncConnection, de: date | None = None, ate: date | None = None) -> dict[str, Decimal]:
        conds, params = periodo("data", de, ate)
        return await fetch_one(
            conn,
            """SELECT coalesce(sum(valor) FILTER (WHERE tipo = 'receita'), 0) AS receitas,
                      coalesce(sum(valor) FILTER (WHERE tipo = 'despesa'), 0) AS despesas,
                      coalesce(sum(CASE tipo WHEN 'receita' THEN valor ELSE -valor END), 0) AS saldo
               FROM lancamento""" + where(conds),
            params,
        )
