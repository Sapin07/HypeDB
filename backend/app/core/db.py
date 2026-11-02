from app.core.config import settings
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

pool = AsyncConnectionPool(
    conninfo=settings.conninfo,
    kwargs={"row_factory": dict_row},
    min_size=1,
    max_size=10,
    open=False,
    check=AsyncConnectionPool.check_connection,
)

async def get_conn():
    async with pool.connection() as conn:
        yield conn
