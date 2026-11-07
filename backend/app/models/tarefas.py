from datetime import date
from enum import StrEnum

from pydantic import BaseModel

class StatusTarefa(StrEnum):
    A_FAZER = "a_fazer"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDA = "concluida"

class Tarefa(BaseModel):
    id_tarefa: int
    id_atividade: int
    id_membro: int | None = None
    titulo: str
    prazo: date | None = None
    data_conclusao: date | None = None
    status: StatusTarefa = StatusTarefa.A_FAZER