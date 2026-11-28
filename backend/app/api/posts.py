from datetime import date

from app.api.deps import Conn, ou_404
from app.api.schemas.posts import PostIn
from app.models.posts import Post, PostAtividade
from app.services.posts import PostAtividadeService, PostService
from fastapi import APIRouter

router = APIRouter(tags=["posts"])


@router.get("/posts")
async def buscar_posts(
    conn: Conn,
    rede: str | None = None,
    id_atividade: int | None = None,
    de: date | None = None,
    ate: date | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Post]:
    return await PostService.search(
        conn, rede=rede, id_atividade=id_atividade, de=de, ate=ate, limit=limit, offset=offset
    )


@router.get("/posts/{id_post}")
async def obter_post(conn: Conn, id_post: int) -> Post:
    return ou_404(await PostService.get(conn, id_post=id_post))


@router.post("/posts", status_code=201)
async def criar_post(conn: Conn, body: PostIn) -> Post:
    return await PostService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/posts/{id_post}")
async def atualizar_post(conn: Conn, id_post: int, body: PostIn) -> Post:
    return ou_404(await PostService.update(conn, body.model_dump(), id_post=id_post))


@router.delete("/posts/{id_post}", status_code=204)
async def remover_post(conn: Conn, id_post: int) -> None:
    ou_404(await PostService.delete(conn, id_post=id_post))


# Atividades divulgadas pelo post

@router.get("/posts/{id_post}/atividades")
async def listar_atividades_post(conn: Conn, id_post: int) -> list[PostAtividade]:
    return await PostAtividadeService.list(conn, id_post=id_post)


@router.post("/posts/{id_post}/atividades/{id_atividade}", status_code=201)
async def vincular_atividade_post(conn: Conn, id_post: int, id_atividade: int) -> PostAtividade:
    return await PostAtividadeService.create(conn, {"id_post": id_post, "id_atividade": id_atividade})


@router.delete("/posts/{id_post}/atividades/{id_atividade}", status_code=204)
async def desvincular_atividade_post(conn: Conn, id_post: int, id_atividade: int) -> None:
    ou_404(await PostAtividadeService.delete(conn, id_post=id_post, id_atividade=id_atividade))
