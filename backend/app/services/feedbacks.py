from datetime import date

from psycopg import AsyncConnection

from app.models.feedbacks import Feedback
from app.services.crud import CrudService, periodo
from app.services.db import fetch_one


class FeedbackService(CrudService[Feedback]):
    table, model, pk = "feedback", Feedback, ("id_feedback",)

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        id_atividade: int | None = None,
        de: date | None = None,
        ate: date | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Feedback]:
        extra, params = periodo("data", de, ate)
        return await FeedbackService.list(
            conn, extra=extra, params=params, id_atividade=id_atividade, order_by="data", desc=True, limit=limit, offset=offset
        )

    @staticmethod
    async def media_nota(conn: AsyncConnection, id_atividade: int) -> dict:
        """{'media': float | None, 'total': int} (só feedbacks com nota)."""
        return await fetch_one(
            conn,
            "SELECT avg(nota)::float AS media, count(nota) AS total FROM feedback WHERE id_atividade = %s",
            (id_atividade,),
        )
