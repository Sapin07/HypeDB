from typing import Annotated

from app.core.db import get_conn
from fastapi import Depends, HTTPException
from psycopg import AsyncConnection

Conn = Annotated[AsyncConnection, Depends(get_conn, scope="function")]


def ou_404[T](obj: T | None) -> T:
    if not obj:
        raise HTTPException(404, "não encontrado")
    return obj
