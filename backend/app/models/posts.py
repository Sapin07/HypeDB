from datetime import date, datetime

from pydantic import BaseModel, Field

class Post(BaseModel):
    id_post: int
    url: str | None = None
    rede: str
    data_publicacao: date | None = None
    atualizado_em: datetime | None = None
    visualizacoes: int = Field(default=0, ge=0)
    curtidas: int = Field(default=0, ge=0)
    comentarios: int = Field(default=0, ge=0)
    compartilhamentos: int = Field(default=0, ge=0)


class PostAtividade(BaseModel):
    id_post: int
    id_atividade: int