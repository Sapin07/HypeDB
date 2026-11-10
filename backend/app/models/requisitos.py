from pydantic import BaseModel

class Requisito(BaseModel):
    id_requisito: int
    nome: str
    descricao: str | None = None

class AtividadeRequisito(BaseModel):
    id_atividade: int
    id_requisito: int
    nivel: int | None = None
    obrigatorio: bool = False