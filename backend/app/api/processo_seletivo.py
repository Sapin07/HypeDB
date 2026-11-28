from app.api.deps import Conn, ou_404
from app.api.schemas.processo_seletivo import CandidataSeIn, ProcessoSeletivoIn
from app.models.processo_seletivo import (
    CandidataSe,
    EtapaSelecao,
    ProcessoSeletivo,
    StatusCandidatura,
)
from app.services.processo_seletivo import CandidataSeService, ProcessoSeletivoService
from fastapi import APIRouter

router = APIRouter(tags=["processo seletivo"])


@router.get("/processos-seletivos")
async def listar_processos(conn: Conn) -> list[ProcessoSeletivo]:
    return await ProcessoSeletivoService.list(conn, order_by="edicao", desc=True, limit=1000)


@router.get("/processos-seletivos/{id_processo}")
async def obter_processo(conn: Conn, id_processo: int) -> ProcessoSeletivo:
    return ou_404(await ProcessoSeletivoService.get(conn, id_processo=id_processo))


@router.post("/processos-seletivos", status_code=201)
async def criar_processo(conn: Conn, body: ProcessoSeletivoIn) -> ProcessoSeletivo:
    return await ProcessoSeletivoService.create(conn, body.model_dump())


@router.put("/processos-seletivos/{id_processo}")
async def atualizar_processo(conn: Conn, id_processo: int, body: ProcessoSeletivoIn) -> ProcessoSeletivo:
    return ou_404(await ProcessoSeletivoService.update(conn, body.model_dump(), id_processo=id_processo))


@router.delete("/processos-seletivos/{id_processo}", status_code=204)
async def remover_processo(conn: Conn, id_processo: int) -> None:
    ou_404(await ProcessoSeletivoService.delete(conn, id_processo=id_processo))


# Candidaturas do processo

@router.get("/processos-seletivos/{id_processo}/candidaturas")
async def listar_candidaturas(
    conn: Conn,
    id_processo: int,
    etapa: EtapaSelecao | None = None,
    status: StatusCandidatura | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[CandidataSe]:
    return await CandidataSeService.list(
        conn, id_processo=id_processo, etapa=etapa, status=status, limit=limit, offset=offset
    )


@router.post("/processos-seletivos/{id_processo}/candidaturas", status_code=201)
async def criar_candidatura(conn: Conn, id_processo: int, body: CandidataSeIn) -> CandidataSe:
    return await CandidataSeService.create(conn, {**body.model_dump(exclude_unset=True), "id_processo": id_processo})


@router.put("/processos-seletivos/{id_processo}/candidaturas/{id_pessoa}/{etapa}")
async def atualizar_candidatura(
    conn: Conn, id_processo: int, id_pessoa: int, etapa: EtapaSelecao, body: CandidataSeIn
) -> CandidataSe:
    return ou_404(
        await CandidataSeService.update(
            conn, body.model_dump(), id_pessoa=id_pessoa, id_processo=id_processo, etapa=etapa
        )
    )


@router.delete("/processos-seletivos/{id_processo}/candidaturas/{id_pessoa}/{etapa}", status_code=204)
async def remover_candidatura(conn: Conn, id_processo: int, id_pessoa: int, etapa: EtapaSelecao) -> None:
    ou_404(await CandidataSeService.delete(conn, id_pessoa=id_pessoa, id_processo=id_processo, etapa=etapa))
