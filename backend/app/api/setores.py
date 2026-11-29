from datetime import date

from app.api.deps import Conn, ou_404
from app.api.schemas.setores import CargoIn, Encerramento, SetorIn, Transferencia
from app.models.setores import Cargo, Ocupa, Setor
from app.services.setores import CargoService, OcupaService, SetorService
from fastapi import APIRouter

router = APIRouter(tags=["setores"])


# Setor

@router.get("/setores")
async def listar_setores(conn: Conn) -> list[Setor]:
    return await SetorService.list(conn, order_by="nome", limit=1000)


@router.get("/setores/{id_setor}")
async def obter_setor(conn: Conn, id_setor: int) -> Setor:
    return ou_404(await SetorService.get(conn, id_setor=id_setor))


@router.post("/setores", status_code=201)
async def criar_setor(conn: Conn, body: SetorIn) -> Setor:
    return await SetorService.create(conn, body.model_dump())


@router.put("/setores/{id_setor}")
async def atualizar_setor(conn: Conn, id_setor: int, body: SetorIn) -> Setor:
    return ou_404(await SetorService.update(conn, body.model_dump(), id_setor=id_setor))


@router.delete("/setores/{id_setor}", status_code=204)
async def remover_setor(conn: Conn, id_setor: int) -> None:
    ou_404(await SetorService.delete(conn, id_setor=id_setor))


# Cargo

@router.get("/cargos")
async def listar_cargos(conn: Conn) -> list[Cargo]:
    return await CargoService.list(conn, limit=1000)


@router.post("/cargos", status_code=201)
async def criar_cargo(conn: Conn, body: CargoIn) -> Cargo:
    return await CargoService.create(conn, body.model_dump())


@router.put("/cargos/{id_cargo}")
async def atualizar_cargo(conn: Conn, id_cargo: int, body: CargoIn) -> Cargo:
    return ou_404(await CargoService.update(conn, body.model_dump(), id_cargo=id_cargo))


@router.delete("/cargos/{id_cargo}", status_code=204)
async def remover_cargo(conn: Conn, id_cargo: int) -> None:
    ou_404(await CargoService.delete(conn, id_cargo=id_cargo))


# Ocupa (membro x setor x cargo, com histórico)

@router.get("/ocupa")
async def buscar_ocupa(
    conn: Conn,
    id_setor: int | None = None,
    id_membro: int | None = None,
    id_cargo: int | None = None,
    apenas_ativas: bool = True,
    limit: int = 100,
    offset: int = 0,
) -> list[Ocupa]:
    return await OcupaService.search(
        conn, id_setor=id_setor, id_membro=id_membro, id_cargo=id_cargo, apenas_ativas=apenas_ativas,
        limit=limit, offset=offset,
    )


@router.post("/ocupa", status_code=201)
async def criar_ocupa(conn: Conn, body: Ocupa) -> Ocupa:
    return await OcupaService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/ocupa/{id_membro}/{id_setor}/{data_inicio}")
async def atualizar_ocupa(conn: Conn, id_membro: int, id_setor: int, data_inicio: date, body: Ocupa) -> Ocupa:
    return ou_404(
        await OcupaService.update(
            conn, body.model_dump(), id_membro=id_membro, id_setor=id_setor, data_inicio=data_inicio
        )
    )


@router.post("/ocupa/{id_membro}/{id_setor}/{data_inicio}/encerrar")
async def encerrar_ocupa(
    conn: Conn, id_membro: int, id_setor: int, data_inicio: date, body: Encerramento
) -> Ocupa:
    return ou_404(await OcupaService.encerrar(conn, id_membro, id_setor, data_inicio, body.data_fim))


@router.post("/ocupa/{id_membro}/{id_setor}/{data_inicio}/transferir", status_code=201)
async def transferir_ocupa(
    conn: Conn, id_membro: int, id_setor: int, data_inicio: date, body: Transferencia
) -> Ocupa:
    """Muda o membro de setor e/ou cargo: fecha o cargo atual na véspera e abre o novo."""
    return await OcupaService.transferir(
        conn, id_membro, id_setor, data_inicio, novo_setor=body.id_setor, novo_cargo=body.id_cargo, data=body.data
    )


@router.delete("/ocupa/{id_membro}/{id_setor}/{data_inicio}", status_code=204)
async def remover_ocupa(conn: Conn, id_membro: int, id_setor: int, data_inicio: date) -> None:
    ou_404(await OcupaService.delete(conn, id_membro=id_membro, id_setor=id_setor, data_inicio=data_inicio))
