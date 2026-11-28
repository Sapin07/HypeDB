from app.api.deps import Conn, ou_404
from app.api.schemas.requisitos import AtividadeRequisitoIn, RequisitoIn
from app.models.requisitos import AtividadeRequisito, Requisito
from app.services.requisitos import AtividadeRequisitoService, RequisitoService
from fastapi import APIRouter

router = APIRouter(tags=["requisitos"])


@router.get("/requisitos")
async def listar_requisitos(conn: Conn) -> list[Requisito]:
    return await RequisitoService.list(conn, order_by="nome", limit=1000)


@router.get("/requisitos/{id_requisito}")
async def obter_requisito(conn: Conn, id_requisito: int) -> Requisito:
    return ou_404(await RequisitoService.get(conn, id_requisito=id_requisito))


@router.post("/requisitos", status_code=201)
async def criar_requisito(conn: Conn, body: RequisitoIn) -> Requisito:
    return await RequisitoService.create(conn, body.model_dump())


@router.put("/requisitos/{id_requisito}")
async def atualizar_requisito(conn: Conn, id_requisito: int, body: RequisitoIn) -> Requisito:
    return ou_404(await RequisitoService.update(conn, body.model_dump(), id_requisito=id_requisito))


@router.delete("/requisitos/{id_requisito}", status_code=204)
async def remover_requisito(conn: Conn, id_requisito: int) -> None:
    ou_404(await RequisitoService.delete(conn, id_requisito=id_requisito))


# Requisitos de uma atividade

@router.get("/atividades/{id_atividade}/requisitos")
async def listar_requisitos_atividade(conn: Conn, id_atividade: int) -> list[AtividadeRequisito]:
    return await AtividadeRequisitoService.list(conn, id_atividade=id_atividade)


@router.post("/atividades/{id_atividade}/requisitos/{id_requisito}", status_code=201)
async def adicionar_requisito_atividade(
    conn: Conn, id_atividade: int, id_requisito: int, body: AtividadeRequisitoIn
) -> AtividadeRequisito:
    return await AtividadeRequisitoService.create(
        conn, {**body.model_dump(), "id_atividade": id_atividade, "id_requisito": id_requisito}
    )


@router.put("/atividades/{id_atividade}/requisitos/{id_requisito}")
async def atualizar_requisito_atividade(
    conn: Conn, id_atividade: int, id_requisito: int, body: AtividadeRequisitoIn
) -> AtividadeRequisito:
    return ou_404(
        await AtividadeRequisitoService.update(
            conn, body.model_dump(), id_atividade=id_atividade, id_requisito=id_requisito
        )
    )


@router.delete("/atividades/{id_atividade}/requisitos/{id_requisito}", status_code=204)
async def remover_requisito_atividade(conn: Conn, id_atividade: int, id_requisito: int) -> None:
    ou_404(await AtividadeRequisitoService.delete(conn, id_atividade=id_atividade, id_requisito=id_requisito))
