from datetime import date
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, Field

class TipoLancamento(StrEnum):
    RECEITA = "receita"
    DESPESA = "despesa"

class Parceiro(BaseModel):
    id_parceiro: int
    nome: str
    tipo: str | None = None
    contato: str | None = None

class ParceiroAtividade(BaseModel):
    id_parceiro: int
    id_atividade: int


class Lancamento(BaseModel):
    id_lancamento: int
    id_parceiro: int | None = None
    tipo: TipoLancamento
    valor: Decimal = Field(ge=0)
    data: date
    categoria: str | None = None
    descricao: str | None = None