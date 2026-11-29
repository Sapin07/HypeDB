from datetime import date
from typing import Annotated

from app.api.deps import Conn, ou_404
from app.api.schemas.atividades import (
    AtividadeDetalhe,
    AtividadeExtensaoIn,
    AtividadeIn,
    ChamadaAEIn,
)
from app.models.atividades import (
    Atividade,
    AtividadeExtensao,
    ChamadaAE,
    StatusAtividade,
    SubtipoAtividade,
)
from app.services.atividades import (
    AtividadeExtensaoService,
    AtividadeService,
    ChamadaAEService,
)
from fastapi import APIRouter, Query

router = APIRouter(tags=["atividades"])



@router.get("/atividades")
async def buscar_atividades(
    conn: Conn,
    subtipo: SubtipoAtividade | None = None,
    status: Annotated[list[StatusAtividade] | None, Query()] = None,
    de: date | None = None,
    ate: date | None = None,
    id_setor: int | None = None,
    q: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[AtividadeDetalhe | Atividade]:
    return await AtividadeService.search(
        conn, subtipo=subtipo, status=status, de=de, ate=ate, id_setor=id_setor, q=q, limit=limit, offset=offset
    )


@router.get("/atividades/{id_atividade}")
async def obter_atividade(conn: Conn, id_atividade: int) -> AtividadeDetalhe:
    return ou_404(await AtividadeService.get(conn, id_atividade))


@router.post("/atividades", status_code=201)
async def criar_atividade(conn: Conn, body: AtividadeIn) -> AtividadeDetalhe:
    return await AtividadeService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/atividades/{id_atividade}")
async def atualizar_atividade(conn: Conn, id_atividade: int, body: AtividadeIn) -> AtividadeDetalhe:
    return ou_404(await AtividadeService.update(conn, id_atividade, body.model_dump()))


@router.delete("/atividades/{id_atividade}", status_code=204)
async def remover_atividade(conn: Conn, id_atividade: int) -> None:
    ou_404(await AtividadeService.delete(conn, id_atividade))


# AEX

@router.get("/atividades-extensao")
async def listar_atividades_extensao(conn: Conn) -> list[AtividadeExtensao]:
    return await AtividadeExtensaoService.list(conn, order_by="sigla", limit=1000)


@router.get("/atividades-extensao/{id_ae}")
async def obter_atividade_extensao(conn: Conn, id_ae: int) -> AtividadeExtensao:
    return ou_404(await AtividadeExtensaoService.get(conn, id_ae=id_ae))


@router.post("/atividades-extensao", status_code=201)
async def criar_atividade_extensao(conn: Conn, body: AtividadeExtensaoIn) -> AtividadeExtensao:
    return await AtividadeExtensaoService.create(conn, body.model_dump())


@router.put("/atividades-extensao/{id_ae}")
async def atualizar_atividade_extensao(conn: Conn, id_ae: int, body: AtividadeExtensaoIn) -> AtividadeExtensao:
    return ou_404(await AtividadeExtensaoService.update(conn, body.model_dump(), id_ae=id_ae))


@router.delete("/atividades-extensao/{id_ae}", status_code=204)
async def remover_atividade_extensao(conn: Conn, id_ae: int) -> None:
    ou_404(await AtividadeExtensaoService.delete(conn, id_ae=id_ae))


# Chamada AE

@router.get("/chamadas-ae")
async def listar_chamadas_ae(conn: Conn) -> list[ChamadaAE]:
    return await ChamadaAEService.list(conn, order_by="periodo", desc=True, limit=1000)


@router.get("/chamadas-ae/{id_chamada}")
async def obter_chamada_ae(conn: Conn, id_chamada: int) -> ChamadaAE:
    return ou_404(await ChamadaAEService.get(conn, id_chamada=id_chamada))


@router.post("/chamadas-ae", status_code=201)
async def criar_chamada_ae(conn: Conn, body: ChamadaAEIn) -> ChamadaAE:
    return await ChamadaAEService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/chamadas-ae/{id_chamada}")
async def atualizar_chamada_ae(conn: Conn, id_chamada: int, body: ChamadaAEIn) -> ChamadaAE:
    return ou_404(await ChamadaAEService.update(conn, body.model_dump(), id_chamada=id_chamada))


@router.delete("/chamadas-ae/{id_chamada}", status_code=204)
async def remover_chamada_ae(conn: Conn, id_chamada: int) -> None:
    ou_404(await ChamadaAEService.delete(conn, id_chamada=id_chamada))
