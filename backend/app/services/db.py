"""Helpers para executar queries na conexão vinda de `get_conn`.
Prefiram usar isso para executar as queries
"""
from typing import Any

from psycopg import AsyncConnection
from psycopg.abc import Query
from psycopg.rows import class_row, dict_row
from pydantic import BaseModel

Params = tuple | list | dict | None


def _cursor(conn: AsyncConnection, model: type[BaseModel] | None):
    return conn.cursor(row_factory=class_row(model) if model else dict_row)


async def fetch_all[T: BaseModel](
    conn: AsyncConnection, query: Query, params: Params = None, model: type[T] | None = None
) -> list[T] | list[dict[str, Any]]:
    async with _cursor(conn, model) as cur:
        await cur.execute(query, params)
        return await cur.fetchall()


async def fetch_one[T: BaseModel](
    conn: AsyncConnection, query: Query, params: Params = None, model: type[T] | None = None
) -> T | dict[str, Any] | None:
    """Também serve para INSERT/UPDATE + RETURNING"""
    async with _cursor(conn, model) as cur:
        await cur.execute(query, params)
        return await cur.fetchone()


async def execute(conn: AsyncConnection, query: Query, params: Params = None) -> int:
    """INSERT/UPDATE/DELETE sem retorno. Devolve o número de linhas afetadas."""
    async with conn.cursor() as cur:
        await cur.execute(query, params)
        return cur.rowcount
