from datetime import date
from enum import StrEnum

from pydantic import BaseModel


class StatusMembro(StrEnum):
    ATIVO = "ativo"
    INATIVO = "inativo"
    EX_MEMBRO = "ex-membro"


class Pessoa(BaseModel):
    id_pessoa: int
    nome: str
    email: str | None = None
    telefone: str | None = None
    data_nascimento: date | None = None
    escolaridade: str | None = None
    instituicao: str | None = None
    cidade: str | None = None


class Membro(BaseModel):
    id_pessoa: int
    nusp: str | None = None
    curso_graduacao: str | None = None
    ano_ingresso_graduacao: int | None = None
    discord: str | None = None
    telegram: str | None = None
    nivel_formacao: str | None = None
    data_entrada: date
    data_saida: date | None = None
    motivo_saida: str | None = None
    status: StatusMembro = StatusMembro.ATIVO
