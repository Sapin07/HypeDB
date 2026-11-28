from datetime import date, datetime

from pydantic import BaseModel, Field


class PostIn(BaseModel):
    url: str | None = None
    rede: str
    data_publicacao: date | None = None
    atualizado_em: datetime | None = None
    visualizacoes: int = Field(default=0, ge=0)
    curtidas: int = Field(default=0, ge=0)
    comentarios: int = Field(default=0, ge=0)
    compartilhamentos: int = Field(default=0, ge=0)
