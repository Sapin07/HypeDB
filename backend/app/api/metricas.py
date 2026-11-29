from datetime import date
from typing import Annotated, Literal

from app.api.deps import Conn
from app.models.atividades import StatusAtividade, SubtipoAtividade
from app.services.atividades import AtividadeService
from app.services.feedbacks import FeedbackService
from app.services.parceiros import LancamentoService
from app.services.participacoes import ParticipacaoService
from app.services.pessoa import PessoaService
from app.services.posts import PostService
from app.services.requisitos import RequisitoService
from app.services.setores import OcupaService
from app.services.tarefas import TarefaService
from fastapi import APIRouter, Query

router = APIRouter(prefix="/metricas", tags=["métricas"])


# Atividades

@router.get("/eventos-recentes")
async def eventos_recentes(
    conn: Conn,
    de: date | None = None,
    ate: date | None = None,
    status: StatusAtividade | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[dict]:
    return await AtividadeService.eventos_recentes(conn, de=de, ate=ate, status=status, limit=limit, offset=offset)


@router.get("/impacto-aex")
async def impacto_aex(
    conn: Conn, de: date | None = None, ate: date | None = None, id_ae: int | None = None
) -> list[dict]:
    return await AtividadeService.impacto_aex(conn, de=de, ate=ate, id_ae=id_ae)


# Participações

@router.get("/participantes-atividade/{id_atividade}")
async def participantes_atividade(conn: Conn, id_atividade: int, limit: int = 100, offset: int = 0) -> list[dict]:
    """Todas as participações da atividade (qualquer subtipo), com papel e categoria da pessoa."""
    return await ParticipacaoService.participantes_atividade(conn, id_atividade, limit=limit, offset=offset)


@router.get("/historico-pessoa/{id_pessoa}")
async def historico_pessoa(
    conn: Conn,
    id_pessoa: int,
    subtipo: SubtipoAtividade | None = None,
    id_papel: int | None = None,
    de: date | None = None,
    ate: date | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    return await ParticipacaoService.historico_pessoa(
        conn, id_pessoa, subtipo=subtipo, id_papel=id_papel, de=de, ate=ate, limit=limit, offset=offset
    )


@router.get("/mais-participativos")
async def mais_participativos(
    conn: Conn,
    id_atividade: int | None = None,
    subtipo: SubtipoAtividade | None = None,
    id_setor: int | None = None,
    de: date | None = None,
    ate: date | None = None,
    metrica: Literal["participacoes", "presencas", "horas"] = "participacoes",
    categoria: Literal["membro", "colaborador", "externo"] | None = None,
    limite: int = 10,
) -> list[dict]:
    return await ParticipacaoService.mais_participativos(
        conn, id_atividade=id_atividade, subtipo=subtipo, id_setor=id_setor, de=de, ate=ate,
        metrica=metrica, categoria=categoria, limite=limite,
    )


@router.get("/menos-participativos")
async def menos_participativos(
    conn: Conn,
    de: date,
    ate: date,
    rede: str | None = None,
    criterio: Literal["participacoes", "impacto"] = "participacoes",
    limite: int = 10,
) -> list[dict]:
    return await ParticipacaoService.menos_participativos(
        conn, de, ate, rede=rede, criterio=criterio, limite=limite
    )


@router.get("/atuacao-por-papel")
async def atuacao_por_papel(
    conn: Conn,
    de: date | None = None,
    ate: date | None = None,
    id_papel: int | None = None,
    ordem: Literal["mais", "menos"] = "mais",
    limite: int = 5,
) -> list[dict]:
    return await ParticipacaoService.atuacao_por_papel(
        conn, de=de, ate=ate, id_papel=id_papel, ordem=ordem, limite=limite
    )


# Pessoas e setores

@router.get("/atuacao-por-cargo")
async def atuacao_por_cargo(
    conn: Conn,
    de: date | None = None,
    ate: date | None = None,
    id_setor: int | None = None,
    id_cargo: int | None = None,
    ordem: Literal["mais", "menos"] = "mais",
    limite: int = 5,
) -> list[dict]:
    return await OcupaService.atuacao_por_cargo(
        conn, de=de, ate=ate, id_setor=id_setor, id_cargo=id_cargo, ordem=ordem, limite=limite
    )


@router.get("/pessoas-por-expertise")
async def pessoas_por_expertise(
    conn: Conn,
    id_area: int | None = None,
    id_expertise: int | None = None,
    vinculo: Literal["membro", "colaborador"] | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Exige id_area ou id_expertise (400 sem nenhum)."""
    return await PessoaService.por_expertise(
        conn, id_area=id_area, id_expertise=id_expertise, vinculo=vinculo, limit=limit, offset=offset
    )


# Tarefas e projetos

@router.get("/carga-membros")
async def carga_membros(
    conn: Conn, de: date | None = None, ate: date | None = None, id_setor: int | None = None
) -> list[dict]:
    """Por membro ativo; projetos em aberto, tarefas abertas, atrasadas e concluídas no período."""
    return await TarefaService.carga_membros(conn, de=de, ate=ate, id_setor=id_setor)


@router.get("/progresso-projetos")
async def progresso_projetos(
    conn: Conn, status: Annotated[list[StatusAtividade] | None, Query()] = None
) -> list[dict]:
    return await TarefaService.progresso_projetos(conn, status=status)


# Posts

@router.get("/posts/por-rede")
async def posts_por_rede(
    conn: Conn, de: date | None = None, ate: date | None = None,
    rede: str | None = None, id_atividade: int | None = None,
) -> list[dict]:
    return await PostService.metricas_por_rede(conn, de=de, ate=ate, rede=rede, id_atividade=id_atividade)


@router.get("/posts/por-mes")
async def posts_por_mes(
    conn: Conn, de: date | None = None, ate: date | None = None,
    rede: str | None = None, id_atividade: int | None = None,
) -> list[dict]:
    return await PostService.metricas_por_mes(conn, de=de, ate=ate, rede=rede, id_atividade=id_atividade)


@router.get("/posts/por-atividade")
async def posts_por_atividade(
    conn: Conn, de: date | None = None, ate: date | None = None,
    rede: str | None = None, id_atividade: int | None = None,
) -> list[dict]:
    return await PostService.metricas_por_atividade(conn, de=de, ate=ate, rede=rede, id_atividade=id_atividade)


@router.get("/posts/top")
async def top_posts(
    conn: Conn, de: date | None = None, ate: date | None = None,
    rede: str | None = None, id_atividade: int | None = None, limite: int = 5,
) -> list[dict]:
    return await PostService.top_posts(conn, de=de, ate=ate, rede=rede, id_atividade=id_atividade, limite=limite)


# Requisitos, finanças e feedback

@router.get("/requisitos-demandados")
async def requisitos_demandados(
    conn: Conn,
    subtipo: SubtipoAtividade | None = None,
    de: date | None = None,
    ate: date | None = None,
    limite: int = 10,
) -> list[dict]:
    return await RequisitoService.mais_demandados(conn, subtipo=subtipo, de=de, ate=ate, limite=limite)


@router.get("/saldo")
async def saldo(conn: Conn, de: date | None = None, ate: date | None = None) -> dict:
    """{receitas, despesas, saldo} no período."""
    return await LancamentoService.saldo(conn, de, ate)


@router.get("/feedback-media/{id_atividade}")
async def feedback_media(conn: Conn, id_atividade: int) -> dict:
    """{media, total}; só feedbacks com nota."""
    return await FeedbackService.media_nota(conn, id_atividade)
