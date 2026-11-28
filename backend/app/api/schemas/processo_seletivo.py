from datetime import date

from app.models.processo_seletivo import EtapaSelecao, StatusCandidatura
from pydantic import BaseModel, Field


class ProcessoSeletivoIn(BaseModel):
    edicao: str
    data_inicio: date | None = None
    data_fim: date | None = None
    vagas: int | None = Field(default=None, ge=0)


class CandidataSeIn(BaseModel):
    id_pessoa: int
    etapa: EtapaSelecao
    status: StatusCandidatura = StatusCandidatura.INSCRITO
    data: date
