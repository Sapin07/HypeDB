from datetime import date

from pydantic import BaseModel, Field


class FeedbackIn(BaseModel):
    id_atividade: int
    data: date
    nota: int | None = Field(default=None, ge=0, le=10)
    comentario: str | None = None
    origem: str | None = None
