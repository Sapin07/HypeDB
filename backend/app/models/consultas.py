"""Contrato das consultas analíticas RC01-RC09 (ver docs/consultas.md).

Cada consulta `backend/db/queries/rcNN_nome.sql` tem dois models:
  * `RCNNNomeParams`: os parâmetros, validados como o FastAPI validaria nas rotas
    (por exemplo `Annotated[RCNNNomeParams, Query()]`);
  * `RCNNNomeLinha`: uma linha da resposta. Os campos têm o mesmo nome das colunas do SQL,
    porque o `fetch_all` do back monta o model com `class_row`.
Os tipos TypeScript equivalentes ficam em `frontend/src/interfaces/consultas.ts`.
"""
from datetime import date
from enum import StrEnum

from app.models.atividades import StatusAtividade, SubtipoAtividade
from app.models.participacoes import StatusParticipacao
from pydantic import BaseModel, Field, model_validator


# ---------------------------------------------------------------------------
# Enums compartilhados (SubtipoAtividade, StatusAtividade e StatusParticipacao vêm de outros models)
# ---------------------------------------------------------------------------
class MetricaRanking(StrEnum):  # RC02
    PARTICIPACOES = "participacoes"  # atividades distintas com participação válida
    PRESENCAS = "presencas"  # atividades distintas em que presente é verdadeiro
    HORAS = "horas"  # soma das horas


class OrdemRanking(StrEnum):  # RC04
    MAIS = "mais"  # os mais atuantes primeiro
    MENOS = "menos"  # os menos atuantes primeiro


class CriterioMenos(StrEnum):  # RC03
    PARTICIPACOES = "participacoes"  # ordena por participações e desempata por impacto
    IMPACTO = "impacto"  # ordena por impacto e desempata por participações


class CategoriaPessoa(StrEnum):  # RC05 e RC07
    MEMBRO = "membro"
    COLABORADOR = "colaborador"
    MEMBRO_E_COLABORADOR = "membro_e_colaborador"
    EXTERNO = "externo"  # nem membro nem colaborador


class VinculoPessoa(StrEnum):  # RC07
    MEMBRO = "membro"  # tem vínculo de membro (inclui quem também é colaborador)
    COLABORADOR = "colaborador"  # tem vínculo de colaborador (inclui quem também é membro)


def _periodo_valido(de: date | None, ate: date | None) -> None:
    if de is not None and ate is not None and de > ate:
        raise ValueError("de deve ser anterior ou igual a ate")


# ---------------------------------------------------------------------------
# RC01: histórico de participação de uma pessoa
# ---------------------------------------------------------------------------
class RC01HistoricoPessoaParams(BaseModel):
    id_pessoa: int = Field(ge=1)  # obrigatório
    subtipo: SubtipoAtividade | None = None
    id_papel: int | None = Field(default=None, ge=1)
    de: date | None = None  # a atividade entra se o seu intervalo cruza o período
    ate: date | None = None
    limit: int = Field(default=50, ge=1, le=200)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC01HistoricoPessoaLinha(BaseModel):
    id_participacao: int
    id_atividade: int
    atividade: str  # nome da atividade
    subtipo: SubtipoAtividade
    data_inicio: date
    data_fim: date | None
    status_atividade: StatusAtividade
    id_papel: int
    papel: str
    status: StatusParticipacao  # da participação; o histórico traz todos os status
    data_inscricao: date
    presente: bool | None
    horas: float | None
    frequencia: float | None  # de 0 a 100
    concluiu: bool | None


# ---------------------------------------------------------------------------
# RC02: os X que mais participaram
# ---------------------------------------------------------------------------
class RC02TopParticipacaoParams(BaseModel):
    id_atividade: int | None = Field(default=None, ge=1)
    subtipo: SubtipoAtividade | None = None  # tipo de atividade (evento, projeto, AEX...)
    id_setor: int | None = Field(default=None, ge=1)  # reuniões e atividades desse setor
    de: date | None = None  # a atividade entra se o seu intervalo cruza o período
    ate: date | None = None
    metrica: MetricaRanking = MetricaRanking.PARTICIPACOES
    limite: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC02TopParticipacaoLinha(BaseModel):
    posicao: int  # RANK pela métrica escolhida; empatados dividem a posição
    id_pessoa: int
    nome: str
    valor: float  # a métrica escolhida
    participacoes: int
    presencas: int
    horas: float


# ---------------------------------------------------------------------------
# RC03: os Y que menos participaram ou impactaram (opcionalmente por rede social)
# ---------------------------------------------------------------------------
class RC03MenosParticipacaoParams(BaseModel):
    de: date  # obrigatórios: o universo e o recorte dependem do período
    ate: date
    rede: str | None = Field(default=None, min_length=1)  # youtube, instagram, linkedin; sem diferenciar caixa
    criterio: CriterioMenos = CriterioMenos.PARTICIPACOES
    limite: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC03MenosParticipacaoLinha(BaseModel):
    posicao: int  # RANK ascendente por (critério, depois a outra métrica); 1 é quem menos participou ou impactou
    id_pessoa: int
    nome: str
    participacoes: int  # atividades distintas com participação válida no recorte
    posts_distintos: int  # posts distintos que divulgam essas atividades
    impacto: int  # soma do engajamento desses posts, cada post uma vez só


# ---------------------------------------------------------------------------
# RC04: pessoas por papel exercido e por cargo ocupado (mais e menos atuantes)
# ---------------------------------------------------------------------------
class RC04AtuacaoPorPapelParams(BaseModel):
    de: date | None = None
    ate: date | None = None
    id_papel: int | None = Field(default=None, ge=1)
    ordem: OrdemRanking = OrdemRanking.MAIS
    limite: int = Field(default=5, ge=1, le=100)  # por papel

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC04AtuacaoPorPapelLinha(BaseModel):
    id_papel: int
    papel: str
    posicao: int  # dentro do papel; vale só para quem exerceu o papel no recorte
    id_pessoa: int
    nome: str
    participacoes: int  # atividades distintas em que exerceu o papel
    horas: float


class RC04AtuacaoPorCargoParams(BaseModel):
    de: date | None = None
    ate: date | None = None  # sem ate, o cargo ainda aberto conta até hoje
    id_setor: int | None = Field(default=None, ge=1)
    id_cargo: int | None = Field(default=None, ge=1)
    ordem: OrdemRanking = OrdemRanking.MAIS
    limite: int = Field(default=5, ge=1, le=100)  # por setor e cargo

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC04AtuacaoPorCargoLinha(BaseModel):
    id_setor: int
    setor: str
    id_cargo: int
    cargo: str
    posicao: int  # dentro do setor e cargo
    id_pessoa: int
    nome: str
    dias_no_cargo: int  # dias (inclusive) dentro do período, somando os períodos da pessoa


# ---------------------------------------------------------------------------
# RC05: eventos do mais recente ao menos recente e seus participantes
# ---------------------------------------------------------------------------
class RC05EventosRecentesParams(BaseModel):
    de: date | None = None
    ate: date | None = None
    status: StatusAtividade | None = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC05EventosRecentesLinha(BaseModel):
    id_atividade: int
    nome: str
    tipo_evento: str | None
    capacidade: int | None
    data_inicio: date
    data_fim: date | None
    status: StatusAtividade
    participantes: int  # pessoas distintas com participação válida
    membros: int  # quem é membro e colaborador conta em membros e em colaboradores
    colaboradores: int
    externos: int  # nem membro nem colaborador


class RC05ParticipantesEventoParams(BaseModel):
    id_atividade: int = Field(ge=1)  # obrigatório; precisa ser um evento
    limit: int = Field(default=100, ge=1, le=500)
    offset: int = Field(default=0, ge=0)


class RC05ParticipantesEventoLinha(BaseModel):
    id_pessoa: int
    nome: str
    email: str | None
    categoria: CategoriaPessoa
    id_papel: int
    papel: str
    status: StatusParticipacao  # todos os status; a tela filtra
    presente: bool | None
    horas: float | None
    frequencia: float | None
    concluiu: bool | None


# ---------------------------------------------------------------------------
# RC06: requisitos mais demandados
# ---------------------------------------------------------------------------
class RC06RequisitosDemandadosParams(BaseModel):
    subtipo: SubtipoAtividade | None = None  # tipo das atividades que exigem o requisito
    de: date | None = None  # a atividade entra se o seu intervalo cruza o período
    ate: date | None = None
    limite: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC06RequisitosDemandadosLinha(BaseModel):
    posicao: int  # RANK por (atividades, obrigatorias); empatados dividem a posição
    id_requisito: int
    nome: str
    atividades: int  # atividades distintas que exigem o requisito
    obrigatorias: int  # dessas, em quantas ele é obrigatório
    nivel_medio: float | None  # média dos níveis informados; nulo se nenhum nível foi informado


# ---------------------------------------------------------------------------
# RC07: colaboradores e membros por área ou expertise
# ---------------------------------------------------------------------------
class RC07PessoasPorExpertiseParams(BaseModel):
    id_area: int | None = Field(default=None, ge=1)  # pelo menos um entre id_area e id_expertise
    id_expertise: int | None = Field(default=None, ge=1)
    vinculo: VinculoPessoa | None = None
    limit: int = Field(default=50, ge=1, le=200)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def exigir_area_ou_expertise(self):
        if self.id_area is None and self.id_expertise is None:
            raise ValueError("informe id_area ou id_expertise")
        return self


class RC07PessoasPorExpertiseLinha(BaseModel):
    id_pessoa: int
    nome: str
    categoria: CategoriaPessoa  # nunca externo: quem não é membro nem colaborador fica de fora
    id_expertise: int
    expertise: str
    id_area: int
    area: str
    nivel: int | None  # nulo quando o nível não foi informado; aparece por último


# ---------------------------------------------------------------------------
# RC08: dashboard de redes sociais (quatro consultas com os mesmos filtros)
# ---------------------------------------------------------------------------
class _RC08Filtros(BaseModel):
    """Filtros comuns às quatro consultas do dashboard de redes."""

    de: date | None = None  # sobre data_publicacao do post, inclusivo; post sem data sai com qualquer filtro de data
    ate: date | None = None
    rede: str | None = Field(default=None, min_length=1)  # youtube, instagram, linkedin; sem diferenciar caixa
    id_atividade: int | None = Field(default=None, ge=1)  # só os posts que divulgam esta atividade

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC08PorRedeParams(_RC08Filtros):
    """rc08_por_rede."""


class RC08PorRedeLinha(BaseModel):
    rede: str  # em minúsculas
    posts: int
    visualizacoes: int
    curtidas: int
    comentarios: int
    compartilhamentos: int
    engajamento: int  # curtidas + comentarios + compartilhamentos
    taxa_engajamento_pct: float | None  # engajamento / visualizacoes x 100; nulo sem visualizações


class RC08PorMesParams(_RC08Filtros):
    """rc08_por_mes."""


class RC08PorMesLinha(BaseModel):
    mes: str  # 'YYYY-MM'; meses sem posts não aparecem
    rede: str
    posts: int
    visualizacoes: int
    curtidas: int
    comentarios: int
    compartilhamentos: int
    engajamento: int


class RC08PorAtividadeParams(_RC08Filtros):
    """rc08_por_atividade."""


class RC08PorAtividadeLinha(BaseModel):
    id_atividade: int
    nome: str
    subtipo: SubtipoAtividade
    posts: int  # posts distintos que divulgam a atividade
    visualizacoes: int
    curtidas: int
    comentarios: int
    compartilhamentos: int
    engajamento: int
    taxa_engajamento_pct: float | None


class RC08TopPostsParams(_RC08Filtros):
    """rc08_top_posts."""

    limite: int = Field(default=5, ge=1, le=50)


class RC08TopPostsLinha(BaseModel):
    id_post: int
    url: str | None
    rede: str  # em minúsculas
    data_publicacao: date | None
    visualizacoes: int
    curtidas: int
    comentarios: int
    compartilhamentos: int
    engajamento: int
    taxa_engajamento_pct: float | None
    atividades: list[str]  # nomes de todas as atividades que o post divulga, por id_atividade


# ---------------------------------------------------------------------------
# RC09: dashboard de impacto da extensão (um registro por oferecimento de AEX)
# ---------------------------------------------------------------------------
class RC09ImpactoAexParams(BaseModel):
    de: date | None = None  # o oferecimento entra se o seu intervalo cruza o período
    ate: date | None = None
    id_ae: int | None = Field(default=None, ge=1)  # só as edições de uma AEX

    @model_validator(mode="after")
    def validar_periodo(self):
        _periodo_valido(self.de, self.ate)
        return self


class RC09ImpactoAexLinha(BaseModel):
    id_atividade: int
    nome: str
    id_ae: int
    sigla: str
    nome_ae: str
    periodo: str | None
    data_inicio: date
    data_fim: date | None
    status: StatusAtividade
    vagas: int | None
    carga_horaria: float | None
    total_feedbacks: int  # só os feedbacks com nota
    nota_media: float | None  # nulo sem feedback
    pct_positivo: float | None  # 0 a 100; nulo sem feedback
    pct_neutro: float | None
    pct_negativo: float | None
    participantes: int  # inscritos como Participante, o público do curso (sem inscrição cancelada)
    comunidade_atendida: int  # participantes que não são membros
    concluintes: int
    pct_conclusao: float | None  # 0 a 100; nulo sem participantes
