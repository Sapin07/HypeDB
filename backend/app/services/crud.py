"""CRUD genérico por tabela + helpers de WHERE para as queries específicas.
Não recomendo usarmos para as consultas mais complexas (vai ficar ruim de ler)
"""
from datetime import date
from typing import Any, ClassVar

from app.services.db import execute, fetch_all, fetch_one
from psycopg import AsyncConnection, sql
from pydantic import BaseModel


def where(conds: list[str]) -> str:
    return " WHERE " + " AND ".join(conds) if conds else ""


def periodo(col: str, de: date | None, ate: date | None) -> tuple[list[str], list]:
    """col entre 'de' e 'ate' (inclusivo), cada ponta opcional. 'col' vem do código."""
    conds, params = [], []
    if de:
        conds.append(f"{col} >= %s")
        params.append(de)
    if ate:
        conds.append(f"{col} <= %s")
        params.append(ate)
    return conds, params


def _eq(filters: dict[str, Any]) -> tuple[list[sql.Composable], list]:
    """`col = %s` para cada filtro não-None."""
    items = [(k, v) for k, v in filters.items() if v is not None]
    return [sql.SQL("{} = %s").format(sql.Identifier(k)) for k, _ in items], [v for _, v in items]


def _where(conds: list[sql.Composable]) -> sql.Composable:
    return sql.SQL(" WHERE ") + sql.SQL(" AND ").join(conds) if conds else sql.SQL("")


async def insert_row(conn: AsyncConnection, table: str, data: dict, model=None):
    q = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING *").format(
        sql.Identifier(table),
        sql.SQL(", ").join(map(sql.Identifier, data)),
        sql.SQL(", ").join(sql.Placeholder() * len(data)),
    )
    return await fetch_one(conn, q, list(data.values()), model)


async def update_row(conn: AsyncConnection, table: str, data: dict, pk: dict, model=None):
    conds, params = _eq(pk)
    sets = sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(k)) for k in data)
    q = sql.SQL("UPDATE {} SET {}").format(sql.Identifier(table), sets) + _where(conds) + sql.SQL(" RETURNING *")
    return await fetch_one(conn, q, [*data.values(), *params], model)


class CrudService[T: BaseModel]:
    """Base dos services a subclasse define `table`, `model` e `pk` e herda o CRUD
        Queries de busca, inserção, deleção e update bem basicas.
        Evitem exagerar :)

        User guide meus bacanos
        class SetorService(CrudService[Setor]):
            table, model, pk = "setor", Setor, ("id_setor",)

        await SetorService.get(conn, id_setor=1)                  # -> Setor | None (aceita qualquer coluna única)
        await SetorService.get(conn, nome="Marketing")

        await SetorService.list(conn, nome="Marketing")          
        await SetorService.list(conn, order_by="nome", desc=True, limit=20, offset=40)
        await SetorService.list(conn, extra=["nome ILIKE %s"], params=["%mark%"])  # condição SQL crua funfa

        await SetorService.create(conn, {"nome": "Marketing"}) -> Setor criado (sem o >>>id<<<, o banco gera)

        await SetorService.update(conn, {"descricao": "x"}, id_setor=1) -> return = Setor | None, só altera as chaves passadas

        await SetorService.delete(conn, id_setor=1) -> return = True se apagou
    """

    table: ClassVar[str]
    model: type[T]
    pk: ClassVar[tuple[str, ...]]

    @classmethod
    def _pk(cls, pk: dict) -> dict:
        # update/delete exigem a PK
        if set(pk) != set(cls.pk) or None in pk.values():
            raise ValueError(f"{cls.table}: informe a chave completa {cls.pk}")
        return pk

    @classmethod
    async def get(cls, conn: AsyncConnection, **eq) -> T | None:
        """Por PK ou qualquer coluna única (ex.: `codigo_validacao=...`)"""
        conds, params = _eq(eq)
        if not conds:
            raise ValueError(f"{cls.table}: get sem filtro")
        q = sql.SQL("SELECT * FROM {}").format(sql.Identifier(cls.table)) + _where(conds) + sql.SQL(" LIMIT 1")
        return await fetch_one(conn, q, params, cls.model)

    @classmethod
    async def create(cls, conn: AsyncConnection, data: dict) -> T:
        return await insert_row(conn, cls.table, data, cls.model)

    @classmethod
    async def update(cls, conn: AsyncConnection, data: dict, **pk) -> T | None:
        if not data:
            return await cls.get(conn, **cls._pk(pk))
        return await update_row(conn, cls.table, data, cls._pk(pk), cls.model)

    @classmethod
    async def delete(cls, conn: AsyncConnection, **pk) -> bool:
        conds, params = _eq(cls._pk(pk))
        q = sql.SQL("DELETE FROM {}").format(sql.Identifier(cls.table)) + _where(conds)
        return await execute(conn, q, params) > 0

    @classmethod
    async def list(
        cls,
        conn: AsyncConnection,
        *,
        extra: list[str] = (),
        params: list = (),
        order_by: str | None = None,
        desc: bool = False,
        limit: int = 100,
        offset: int = 0,
        **eq,
    ) -> list[T]:
        """Filtros de igualdade em `eq` (none é ignorado) + condições SQL cruas em `extra`/`params`."""
        conds, values = _eq(eq)
        conds += [sql.SQL(c) for c in extra]
        order = sql.SQL(", ").join(map(sql.Identifier, [order_by] if order_by else cls.pk))
        q = (
            sql.SQL("SELECT * FROM {}").format(sql.Identifier(cls.table))
            + _where(conds)
            + sql.SQL(" ORDER BY {}{} LIMIT %s OFFSET %s").format(order, sql.SQL(" DESC" if desc else ""))
        )
        return await fetch_all(conn, q, [*values, *params, limit, offset], cls.model)
