from datetime import date
from typing import Annotated, Literal

from app.models.atividades import (
    AtividadeSetor,
    Evento,
    OferecimentoAEX,
    Projeto,
    Reuniao,
    StatusAtividade,
    SubtipoAtividade,
    TipoProjeto,
)
from pydantic import BaseModel, Field


class _AtividadeIn(BaseModel):
    nome: str
    descricao: str | None = None
    data_inicio: date
    data_fim: date | None = None
    status: StatusAtividade = StatusAtividade.PLANEJADA


class EventoIn(_AtividadeIn):
    subtipo: Literal[SubtipoAtividade.EVENTO]
    tipo_evento: str | None = None
    capacidade: int | None = Field(default=None, gt=0)


class ReuniaoIn(_AtividadeIn):
    subtipo: Literal[SubtipoAtividade.REUNIAO]
    pauta: str | None = None
    link_ata: str | None = None
    id_setor: int | None = None


class AtividadeSetorIn(_AtividadeIn):
    subtipo: Literal[SubtipoAtividade.ATIVIDADE_SETOR]
    tipo: str | None = None
    id_setor: int


class ProjetoIn(_AtividadeIn):
    subtipo: Literal[SubtipoAtividade.PROJETO]
    min_membros: int | None = Field(default=None, gt=0)
    max_membros: int | None = None
    id_chamada: int | None = None
    tipo: list[TipoProjeto] = []


class OferecimentoAEXIn(_AtividadeIn):
    subtipo: Literal[SubtipoAtividade.OFERECIMENTO_AEX]
    id_ae: int
    periodo: str | None = None
    vagas: int | None = Field(default=None, gt=0)
    carga_horaria: float | None = Field(default=None, gt=0)


AtividadeIn = Annotated[
    EventoIn | ReuniaoIn | AtividadeSetorIn | ProjetoIn | OferecimentoAEXIn,
    Field(discriminator="subtipo"),
]

AtividadeDetalhe = Evento | Reuniao | AtividadeSetor | Projeto | OferecimentoAEX


class AtividadeExtensaoIn(BaseModel):
    nome: str
    sigla: str


class ChamadaAEIn(BaseModel):
    periodo: str
    data_inicio: date | None = None
    data_fim: date | None = None
