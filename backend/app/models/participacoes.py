from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field

# ENUM

class StatusParticipacao(StrEnum):
    INSCRITO = "inscrito"
    CONFIRMADO = "confirmado"
    CONCLUIDO = "concluido"
    DESISTENTE = "desistente"
    CANCELADO = "cancelado"

# RESTO

class Papel(BaseModel):
    id_papel = int
    nome: str
    descricao: str | None = None

class Participacao(BaseModel):
    id_participacao: int
    id_pessoa: int
    id_atividade: int
    id_papel: int
    data_inscricao: date
    status: StatusParticipacao = StatusParticipacao.INSCRITO
    presente: bool | None = None
    horas: float | None = Field(default=None, ge=0)
    frequencia: float | None = Field(default=None, ge=0, le=100)
    concluiu: bool | None = None

class Certificado(BaseModel):
    id_certificado: int
    id_participacao: int
    codigo_validacao: str
    data_emissao: date
    carga_horaria: float | None = Field(default=None, ge=0)