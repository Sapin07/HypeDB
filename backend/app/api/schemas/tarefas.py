from datetime import date

from app.models.tarefas import StatusTarefa
from pydantic import BaseModel


class TarefaIn(BaseModel):
    id_atividade: int
    id_membro: int | None = None
    titulo: str
    prazo: date | None = None
    data_conclusao: date | None = None
    status: StatusTarefa = StatusTarefa.A_FAZER


class Conclusao(BaseModel):
    data: date | None = None
