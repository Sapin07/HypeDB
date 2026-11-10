from datetime import date

from pydantic import BaseModel

class Setor(BaseModel):
    id_setor: int
    nome: str
    descricao: str | None = None

class Cargo(BaseModel):
    id_cargo: int
    nome: str

class Ocupa(BaseModel):
    id_membro: int
    id_setor: int
    id_cargo: int
    data_inicio: date
    data_fim: date | None = None