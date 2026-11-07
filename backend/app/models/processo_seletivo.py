from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field

class EtapaSelecao(StrEnum):
    CASE_INICIANTE = "case_iniciante"
    CASE_AVANCADO = "case_avancado"

class StatusCandidatura(StrEnum):
    INSCRITO = "inscrito"
    APROVADO = "aprovado"
    REPROVADO = "reprovado"
    DESISTENTE = "desistente"

class ProcessoSeletivo(BaseModel):
    id_processo: int
    edicao: str
    data_inicio: date | None = None
    data_fim: date | None = None
    vagas: int | None = Field(default=None, ge=0)

class CandidataSe(BaseModel):
    id_pessoa: int
    id_processo: int
    etapa: EtapaSelecao
    status: StatusCandidatura = StatusCandidatura.INSCRITO
    data: date