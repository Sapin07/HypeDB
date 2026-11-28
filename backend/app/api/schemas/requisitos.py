from pydantic import BaseModel


class RequisitoIn(BaseModel):
    nome: str
    descricao: str | None = None


class AtividadeRequisitoIn(BaseModel):
    nivel: int | None = None
    obrigatorio: bool = False
