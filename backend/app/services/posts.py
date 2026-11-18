from datetime import date

from app.models.posts import Post, PostAtividade
from app.services.crud import CrudService, periodo
from psycopg import AsyncConnection


class PostService(CrudService[Post]):
    table, model, pk = "post", Post, ("id_post",)

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        rede: str | None = None,
        id_atividade: int | None = None,
        de: date | None = None,
        ate: date | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Post]:
        extra, params = periodo("data_publicacao", de, ate)
        if id_atividade:
            extra.append("id_post IN (SELECT id_post FROM post_atividade WHERE id_atividade = %s)")
            params.append(id_atividade)
        return await PostService.list(
            conn, extra=extra, params=params, rede=rede, order_by="data_publicacao", desc=True, limit=limit, offset=offset
        )


class PostAtividadeService(CrudService[PostAtividade]):
    table, model, pk = "post_atividade", PostAtividade, ("id_post", "id_atividade")
