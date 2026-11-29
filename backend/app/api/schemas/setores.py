from datetime import date

from pydantic import BaseModel


class SetorIn(BaseModel):
    nome: str
    descricao: str | None = None


class CargoIn(BaseModel):
    nome: str


class Encerramento(BaseModel):
    data_fim: date


class Transferencia(BaseModel):
    id_setor: int  # setor de destino (pode ser o mesmo, mudando só o cargo)
    id_cargo: int
    data: date  # início no novo cargo; o atual termina na véspera
