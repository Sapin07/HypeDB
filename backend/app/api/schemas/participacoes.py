from datetime import date

from app.models.participacoes import StatusParticipacao
from pydantic import BaseModel, Field


class PapelIn(BaseModel):
    nome: str
    descricao: str | None = None


class ParticipacaoIn(BaseModel):
    id_pessoa: int
    id_atividade: int
    id_papel: int
    data_inscricao: date
    status: StatusParticipacao = StatusParticipacao.INSCRITO
    presente: bool | None = None
    horas: float | None = Field(default=None, ge=0)
    frequencia: float | None = Field(default=None, ge=0, le=100)
    concluiu: bool | None = None


class CertificadoIn(BaseModel):
    id_participacao: int
    codigo_validacao: str
    data_emissao: date
    carga_horaria: float | None = Field(default=None, ge=0)
