from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field

# ENUM

class SubtipoAtividade(StrEnum):
    EVENTO = "EVENTO"
    REUNIAO = "REUNIAO"
    ATIVIDADE_SETOR = "ATIVIDADE_SETOR"
    PROJETO = "PROJETO"
    OFERECIMENTO_AEX = "OFERECIMENTO_AEX"

class StatusAtividade(StrEnum):
    PLANEJADA = "planejada"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDA = "concluida"
    CANCELADA = "cancelada"

class TipoProjeto(StrEnum):
    ARTIGO = "artigo"
    DOCUMENTACAO = "documentacao"
    PRATICO = "pratico"
    EVENTO = "evento"

# RESTO

class Atividade(BaseModel):
    id_atividade: int
    subtipo: SubtipoAtividade
    nome: str
    descricao: str | None = None
    data_inicio: date
    data_fim: date | None = None
    status: StatusAtividade = StatusAtividade.PLANEJADA

    # maybe incomplete

class Evento(Atividade):
    tipo_evento: str | None = None
    capacidade: int | None = Field(default = None, gt = 0)

class Reuniao(Atividade):
    pauta: str | None = None
    link_ata: str | None = None
    id_setor: int | None = None

class AtividadeSetor(Atividade):
    tipo: str | None = None
    id_setor: int

class Projeto(Atividade):
    min_membros: int | None = Field(default = None, gt = 0)
    max_membros: int | None = None
    id_chamada: int | None = None
    tipo: list[TipoProjeto] = []

class OferecimentoAEX(Atividade):
    id_ae: int
    periodo: str | None = None
    vagas: int | None = Field(default = None, gt = 0)
    carga_horaria: float | None = Field(default = None, gt = 0)

class AtividadeExtensao(BaseModel):
    id_ae: int
    nome: str
    sigla: str

class ChamadaAE(BaseModel):
    id_chamada: int
    periodo: str
    data_inicio: date | None = None
    data_fim: date | None = None