from datetime import date

from psycopg import AsyncConnection

from app.models.tarefas import StatusTarefa, Tarefa
from app.services.crud import CrudService


class TarefaService(CrudService[Tarefa]):
    table, model, pk = "tarefa", Tarefa, ("id_tarefa",)

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        id_atividade: int | None = None,
        id_membro: int | None = None,
        status: StatusTarefa | None = None,
        atrasadas: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Tarefa]:
        return await TarefaService.list(
            conn,
            extra=["prazo < CURRENT_DATE", "status <> 'concluida'"] if atrasadas else [],
            id_atividade=id_atividade,
            id_membro=id_membro,
            status=status,
            order_by="prazo",
            limit=limit,
            offset=offset,
        )

    @staticmethod
    async def concluir(conn: AsyncConnection, id_tarefa: int, data: date | None = None) -> Tarefa | None:
        """status e data_conclusao mudam juntos"""
        data = {"status": StatusTarefa.CONCLUIDA, "data_conclusao": data or date.today()}
        return await TarefaService.update(conn, data, id_tarefa=id_tarefa)
