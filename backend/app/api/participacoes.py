from app.api.deps import Conn, ou_404
from app.api.schemas.participacoes import CertificadoIn, PapelIn, ParticipacaoIn
from app.models.participacoes import (
    Certificado,
    Papel,
    Participacao,
    StatusParticipacao,
)
from app.services.participacoes import (
    CertificadoService,
    PapelService,
    ParticipacaoService,
)
from fastapi import APIRouter

router = APIRouter(tags=["participações"])


# Papel

@router.get("/papeis")
async def listar_papeis(conn: Conn) -> list[Papel]:
    return await PapelService.list(conn, order_by="nome", limit=1000)


@router.post("/papeis", status_code=201)
async def criar_papel(conn: Conn, body: PapelIn) -> Papel:
    return await PapelService.create(conn, body.model_dump())


@router.put("/papeis/{id_papel}")
async def atualizar_papel(conn: Conn, id_papel: int, body: PapelIn) -> Papel:
    return ou_404(await PapelService.update(conn, body.model_dump(), id_papel=id_papel))


@router.delete("/papeis/{id_papel}", status_code=204)
async def remover_papel(conn: Conn, id_papel: int) -> None:
    ou_404(await PapelService.delete(conn, id_papel=id_papel))


# Participação

@router.get("/participacoes")
async def listar_participacoes(
    conn: Conn,
    id_atividade: int | None = None,
    id_pessoa: int | None = None,
    id_papel: int | None = None,
    status: StatusParticipacao | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Participacao]:
    return await ParticipacaoService.list(
        conn, id_atividade=id_atividade, id_pessoa=id_pessoa, id_papel=id_papel, status=status,
        limit=limit, offset=offset,
    )


@router.get("/participacoes/{id_participacao}")
async def obter_participacao(conn: Conn, id_participacao: int) -> Participacao:
    return ou_404(await ParticipacaoService.get(conn, id_participacao=id_participacao))


@router.post("/participacoes", status_code=201)
async def criar_participacao(conn: Conn, body: ParticipacaoIn) -> Participacao:
    return await ParticipacaoService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/participacoes/{id_participacao}")
async def atualizar_participacao(conn: Conn, id_participacao: int, body: ParticipacaoIn) -> Participacao:
    return ou_404(await ParticipacaoService.update(conn, body.model_dump(), id_participacao=id_participacao))


@router.delete("/participacoes/{id_participacao}", status_code=204)
async def remover_participacao(conn: Conn, id_participacao: int) -> None:
    ou_404(await ParticipacaoService.delete(conn, id_participacao=id_participacao))


# Certificado

@router.get("/certificados")
async def listar_certificados(
    conn: Conn, id_participacao: int | None = None, codigo_validacao: str | None = None,
    limit: int = 100, offset: int = 0,
) -> list[Certificado]:
    return await CertificadoService.list(
        conn, id_participacao=id_participacao, codigo_validacao=codigo_validacao, limit=limit, offset=offset
    )


@router.get("/certificados/{id_certificado}")
async def obter_certificado(conn: Conn, id_certificado: int) -> Certificado:
    return ou_404(await CertificadoService.get(conn, id_certificado=id_certificado))


@router.post("/certificados", status_code=201)
async def criar_certificado(conn: Conn, body: CertificadoIn) -> Certificado:
    return await CertificadoService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/certificados/{id_certificado}")
async def atualizar_certificado(conn: Conn, id_certificado: int, body: CertificadoIn) -> Certificado:
    return ou_404(await CertificadoService.update(conn, body.model_dump(), id_certificado=id_certificado))


@router.delete("/certificados/{id_certificado}", status_code=204)
async def remover_certificado(conn: Conn, id_certificado: int) -> None:
    ou_404(await CertificadoService.delete(conn, id_certificado=id_certificado))
