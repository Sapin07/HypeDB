from datetime import date
from decimal import Decimal

from app.models.parceiros import TipoLancamento
from pydantic import BaseModel, Field


class ParceiroIn(BaseModel):
    nome: str
    tipo: str | None = None
    contato: str | None = None


class LancamentoIn(BaseModel):
    id_parceiro: int | None = None
    tipo: TipoLancamento
    valor: Decimal = Field(ge=0)
    data: date
    categoria: str | None = None
    descricao: str | None = None
