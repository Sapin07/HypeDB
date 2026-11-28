from datetime import date

from pydantic import BaseModel


class SetorIn(BaseModel):
    nome: str
    descricao: str | None = None


class CargoIn(BaseModel):
    nome: str


class Encerramento(BaseModel):
    data_fim: date
