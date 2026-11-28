from datetime import date

from app.api.deps import Conn, ou_404
from app.api.schemas.feedbacks import FeedbackIn
from app.models.feedbacks import Feedback
from app.services.feedbacks import FeedbackService
from fastapi import APIRouter

router = APIRouter(tags=["feedbacks"])


@router.get("/feedbacks")
async def buscar_feedbacks(
    conn: Conn,
    id_atividade: int | None = None,
    de: date | None = None,
    ate: date | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Feedback]:
    return await FeedbackService.search(conn, id_atividade=id_atividade, de=de, ate=ate, limit=limit, offset=offset)


@router.get("/feedbacks/{id_feedback}")
async def obter_feedback(conn: Conn, id_feedback: int) -> Feedback:
    return ou_404(await FeedbackService.get(conn, id_feedback=id_feedback))


@router.post("/feedbacks", status_code=201)
async def criar_feedback(conn: Conn, body: FeedbackIn) -> Feedback:
    return await FeedbackService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/feedbacks/{id_feedback}")
async def atualizar_feedback(conn: Conn, id_feedback: int, body: FeedbackIn) -> Feedback:
    return ou_404(await FeedbackService.update(conn, body.model_dump(), id_feedback=id_feedback))


@router.delete("/feedbacks/{id_feedback}", status_code=204)
async def remover_feedback(conn: Conn, id_feedback: int) -> None:
    ou_404(await FeedbackService.delete(conn, id_feedback=id_feedback))
