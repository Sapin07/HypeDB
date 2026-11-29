from datetime import date

from app.models.pessoa import StatusMembro
from pydantic import BaseModel


class PessoaIn(BaseModel):
    nome: str
    email: str | None = None
    telefone: str | None = None
    data_nascimento: date | None = None
    escolaridade: str | None = None
    instituicao: str | None = None
    cidade: str | None = None


class MembroIn(BaseModel):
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


class ColaboradorIn(BaseModel):
    tipo_vinculo: str | None = None
    organizacao: str | None = None
    link_lattes_linkedin: str | None = None


class CargoInicial(BaseModel):
    id_setor: int
    id_cargo: int


class NovoMembro(BaseModel):
    pessoa: PessoaIn
    membro: MembroIn
    ocupa: CargoInicial


class NovoColaborador(BaseModel):
    pessoa: PessoaIn
    colaborador: ColaboradorIn


class Desligamento(BaseModel):
    data_saida: date
    motivo: str | None = None


class AreaIn(BaseModel):
    nome: str


class ExpertiseIn(BaseModel):
    nome: str
    id_area: int


class PessoaExpertiseIn(BaseModel):
    """id_pessoa e id_expertise vêm da URL."""
    nivel: int | None = None
