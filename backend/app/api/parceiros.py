from datetime import date

from app.api.deps import Conn, ou_404
from app.api.schemas.parceiros import LancamentoIn, ParceiroIn
from app.models.parceiros import Lancamento, Parceiro, ParceiroAtividade, TipoLancamento
from app.services.parceiros import (
    LancamentoService,
    ParceiroAtividadeService,
    ParceiroService,
)
from fastapi import APIRouter

router = APIRouter(tags=["parceiros e finanças"])


# Parceiro

@router.get("/parceiros")
async def listar_parceiros(conn: Conn, tipo: str | None = None) -> list[Parceiro]:
    return await ParceiroService.list(conn, tipo=tipo, order_by="nome", limit=1000)


@router.get("/parceiros/{id_parceiro}")
async def obter_parceiro(conn: Conn, id_parceiro: int) -> Parceiro:
    return ou_404(await ParceiroService.get(conn, id_parceiro=id_parceiro))


@router.post("/parceiros", status_code=201)
async def criar_parceiro(conn: Conn, body: ParceiroIn) -> Parceiro:
    return await ParceiroService.create(conn, body.model_dump())


@router.put("/parceiros/{id_parceiro}")
async def atualizar_parceiro(conn: Conn, id_parceiro: int, body: ParceiroIn) -> Parceiro:
    return ou_404(await ParceiroService.update(conn, body.model_dump(), id_parceiro=id_parceiro))


@router.delete("/parceiros/{id_parceiro}", status_code=204)
async def remover_parceiro(conn: Conn, id_parceiro: int) -> None:
    ou_404(await ParceiroService.delete(conn, id_parceiro=id_parceiro))


# Atividades do parceiro

@router.get("/parceiros/{id_parceiro}/atividades")
async def listar_atividades_parceiro(conn: Conn, id_parceiro: int) -> list[ParceiroAtividade]:
    return await ParceiroAtividadeService.list(conn, id_parceiro=id_parceiro)


@router.post("/parceiros/{id_parceiro}/atividades/{id_atividade}", status_code=201)
async def vincular_atividade_parceiro(conn: Conn, id_parceiro: int, id_atividade: int) -> ParceiroAtividade:
    return await ParceiroAtividadeService.create(conn, {"id_parceiro": id_parceiro, "id_atividade": id_atividade})


@router.delete("/parceiros/{id_parceiro}/atividades/{id_atividade}", status_code=204)
async def desvincular_atividade_parceiro(conn: Conn, id_parceiro: int, id_atividade: int) -> None:
    ou_404(await ParceiroAtividadeService.delete(conn, id_parceiro=id_parceiro, id_atividade=id_atividade))


# Lançamento

@router.get("/lancamentos")
async def buscar_lancamentos(
    conn: Conn,
    tipo: TipoLancamento | None = None,
    de: date | None = None,
    ate: date | None = None,
    id_parceiro: int | None = None,
    categoria: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Lancamento]:
    return await LancamentoService.search(
        conn, tipo=tipo, de=de, ate=ate, id_parceiro=id_parceiro, categoria=categoria, limit=limit, offset=offset
    )


@router.get("/lancamentos/{id_lancamento}")
async def obter_lancamento(conn: Conn, id_lancamento: int) -> Lancamento:
    return ou_404(await LancamentoService.get(conn, id_lancamento=id_lancamento))


@router.post("/lancamentos", status_code=201)
async def criar_lancamento(conn: Conn, body: LancamentoIn) -> Lancamento:
    return await LancamentoService.create(conn, body.model_dump())


@router.put("/lancamentos/{id_lancamento}")
async def atualizar_lancamento(conn: Conn, id_lancamento: int, body: LancamentoIn) -> Lancamento:
    return ou_404(await LancamentoService.update(conn, body.model_dump(), id_lancamento=id_lancamento))


@router.delete("/lancamentos/{id_lancamento}", status_code=204)
async def remover_lancamento(conn: Conn, id_lancamento: int) -> None:
    ou_404(await LancamentoService.delete(conn, id_lancamento=id_lancamento))
