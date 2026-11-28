from app.api.deps import Conn, ou_404
from app.api.schemas.tarefas import Conclusao, TarefaIn
from app.models.tarefas import StatusTarefa, Tarefa
from app.services.tarefas import TarefaService
from fastapi import APIRouter

router = APIRouter(tags=["tarefas"])


@router.get("/tarefas")
async def buscar_tarefas(
    conn: Conn,
    id_atividade: int | None = None,
    id_membro: int | None = None,
    status: StatusTarefa | None = None,
    atrasadas: bool = False,
    limit: int = 100,
    offset: int = 0,
) -> list[Tarefa]:
    return await TarefaService.search(
        conn, id_atividade=id_atividade, id_membro=id_membro, status=status, atrasadas=atrasadas,
        limit=limit, offset=offset,
    )


@router.get("/tarefas/{id_tarefa}")
async def obter_tarefa(conn: Conn, id_tarefa: int) -> Tarefa:
    return ou_404(await TarefaService.get(conn, id_tarefa=id_tarefa))


@router.post("/tarefas", status_code=201)
async def criar_tarefa(conn: Conn, body: TarefaIn) -> Tarefa:
    return await TarefaService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/tarefas/{id_tarefa}")
async def atualizar_tarefa(conn: Conn, id_tarefa: int, body: TarefaIn) -> Tarefa:
    return ou_404(await TarefaService.update(conn, body.model_dump(), id_tarefa=id_tarefa))


@router.post("/tarefas/{id_tarefa}/concluir")
async def concluir_tarefa(conn: Conn, id_tarefa: int, body: Conclusao) -> Tarefa:
    return ou_404(await TarefaService.concluir(conn, id_tarefa, body.data))


@router.delete("/tarefas/{id_tarefa}", status_code=204)
async def remover_tarefa(conn: Conn, id_tarefa: int) -> None:
    ou_404(await TarefaService.delete(conn, id_tarefa=id_tarefa))
