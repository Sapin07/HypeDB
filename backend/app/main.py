from contextlib import asynccontextmanager

import uvicorn
from app.api import (
    atividades,
    feedbacks,
    metricas,
    parceiros,
    participacoes,
    pessoa,
    posts,
    processo_seletivo,
    requisitos,
    setores,
    tarefas,
)
from app.api.deps import Conn
from app.core.config import settings
from app.core.db import pool
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from psycopg import DataError, errors


@asynccontextmanager
async def lifespan(app: FastAPI):
    await pool.open(wait=True)
    yield
    await pool.close()

app = FastAPI(title="HypeDB", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_methods=["*"],
    allow_headers=["*"],
)

for m in (pessoa, atividades, participacoes, posts, setores, requisitos, parceiros, feedbacks, tarefas,
          processo_seletivo, metricas):
    app.include_router(m.router)

def _erro(status: int):
    async def handler(_: Request, exc: Exception) -> JSONResponse:
        detail = getattr(getattr(exc, "diag", None), "message_primary", None) or str(exc)
        return JSONResponse({"detail": detail}, status_code=status)
    return handler

app.add_exception_handler(errors.IntegrityError, _erro(409))  
app.add_exception_handler(errors.RaiseException, _erro(400))
app.add_exception_handler(DataError, _erro(400))
app.add_exception_handler(ValueError, _erro(400))


@app.get("/health")
async def health(conn: Conn):
    await conn.execute("SELECT 1")
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.backend_host, port=settings.backend_port, reload=True)
