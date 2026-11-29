from typing import Literal

from app.api.deps import Conn, ou_404
from app.api.schemas.pessoa import (
    AreaIn,
    ColaboradorIn,
    Desligamento,
    ExpertiseIn,
    MembroIn,
    NovoColaborador,
    NovoMembro,
    PessoaExpertiseIn,
    PessoaIn,
)
from app.models.pessoa import (
    Area,
    Colaborador,
    Expertise,
    Membro,
    Pessoa,
    PessoaExpertise,
    StatusMembro,
)
from app.services.pessoa import (
    AreaService,
    ColaboradorService,
    ExpertiseService,
    MembroService,
    PessoaExpertiseService,
    PessoaService,
)
from fastapi import APIRouter

router = APIRouter(tags=["pessoas"])


# Pessoa

@router.get("/pessoas")
async def buscar_pessoas(
    conn: Conn,
    q: str | None = None,
    tipo: Literal["membro", "colaborador", "externo"] | None = None,
    status: StatusMembro | None = None,
    cidade: str | None = None,
    id_expertise: int | None = None,
    sem_membros_atuais: bool = False,
    limit: int = 100,
    offset: int = 0,
) -> list[Pessoa]:
    return await PessoaService.search(
        conn, q=q, tipo=tipo, status=status, cidade=cidade, id_expertise=id_expertise,
        sem_membros_atuais=sem_membros_atuais, limit=limit, offset=offset,
    )


@router.get("/pessoas/{id_pessoa}")
async def obter_pessoa(conn: Conn, id_pessoa: int) -> Pessoa:
    return ou_404(await PessoaService.get(conn, id_pessoa=id_pessoa))


@router.post("/pessoas", status_code=201)
async def criar_pessoa(conn: Conn, body: PessoaIn) -> Pessoa:
    return await PessoaService.create(conn, body.model_dump(exclude_unset=True))


@router.put("/pessoas/{id_pessoa}")
async def atualizar_pessoa(conn: Conn, id_pessoa: int, body: PessoaIn) -> Pessoa:
    return ou_404(await PessoaService.update(conn, body.model_dump(), id_pessoa=id_pessoa))


@router.delete("/pessoas/{id_pessoa}", status_code=204)
async def remover_pessoa(conn: Conn, id_pessoa: int) -> None:
    ou_404(await PessoaService.delete(conn, id_pessoa=id_pessoa))


# Expertises da pessoa

@router.get("/pessoas/{id_pessoa}/expertises")
async def listar_expertises_pessoa(conn: Conn, id_pessoa: int) -> list[PessoaExpertise]:
    return await PessoaExpertiseService.list(conn, id_pessoa=id_pessoa)


@router.post("/pessoas/{id_pessoa}/expertises/{id_expertise}", status_code=201)
async def adicionar_expertise_pessoa(
    conn: Conn, id_pessoa: int, id_expertise: int, body: PessoaExpertiseIn
) -> PessoaExpertise:
    return await PessoaExpertiseService.create(
        conn, {**body.model_dump(), "id_pessoa": id_pessoa, "id_expertise": id_expertise}
    )


@router.put("/pessoas/{id_pessoa}/expertises/{id_expertise}")
async def atualizar_expertise_pessoa(
    conn: Conn, id_pessoa: int, id_expertise: int, body: PessoaExpertiseIn
) -> PessoaExpertise:
    return ou_404(
        await PessoaExpertiseService.update(conn, body.model_dump(), id_pessoa=id_pessoa, id_expertise=id_expertise)
    )


@router.delete("/pessoas/{id_pessoa}/expertises/{id_expertise}", status_code=204)
async def remover_expertise_pessoa(conn: Conn, id_pessoa: int, id_expertise: int) -> None:
    ou_404(await PessoaExpertiseService.delete(conn, id_pessoa=id_pessoa, id_expertise=id_expertise))


# Membro

@router.get("/membros/quadro")
async def quadro_membros(
    conn: Conn,
    id_setor: int | None = None,
    id_cargo: int | None = None,
    status: StatusMembro | None = None,
    q: str | None = None,
    limit: int = 200,
    offset: int = 0,
) -> list[dict]:
    """Membros com setores/cargos atuais. Declarada antes de /membros/{id_pessoa}."""
    return await MembroService.quadro(
        conn, id_setor=id_setor, id_cargo=id_cargo, status=status, q=q, limit=limit, offset=offset
    )


@router.get("/membros")
async def listar_membros(
    conn: Conn, status: StatusMembro | None = None, limit: int = 100, offset: int = 0
) -> list[Membro]:
    return await MembroService.list(conn, status=status, limit=limit, offset=offset)


@router.get("/membros/{id_pessoa}")
async def obter_membro(conn: Conn, id_pessoa: int) -> Membro:
    return ou_404(await MembroService.get(conn, id_pessoa=id_pessoa))


@router.post("/membros", status_code=201)
async def criar_membro(conn: Conn, body: NovoMembro) -> Membro:
    """Cria pessoa + membro + cargo inicial na mesma transação."""
    _, m = await MembroService.create_com_pessoa(
        conn, body.pessoa.model_dump(exclude_unset=True), body.membro.model_dump(exclude_unset=True),
        body.ocupa.model_dump(),
    )
    return m


@router.put("/membros/{id_pessoa}")
async def atualizar_membro(conn: Conn, id_pessoa: int, body: MembroIn) -> Membro:
    return ou_404(await MembroService.update(conn, body.model_dump(), id_pessoa=id_pessoa))


@router.post("/membros/{id_pessoa}/desligar")
async def desligar_membro(conn: Conn, id_pessoa: int, body: Desligamento) -> Membro:
    return ou_404(await MembroService.desligar(conn, id_pessoa, body.data_saida, body.motivo))


@router.delete("/membros/{id_pessoa}", status_code=204)
async def remover_membro(conn: Conn, id_pessoa: int) -> None:
    ou_404(await MembroService.delete(conn, id_pessoa=id_pessoa))


# Colaborador

@router.get("/colaboradores")
async def listar_colaboradores(conn: Conn, limit: int = 100, offset: int = 0) -> list[Colaborador]:
    return await ColaboradorService.list(conn, limit=limit, offset=offset)


@router.get("/colaboradores/{id_pessoa}")
async def obter_colaborador(conn: Conn, id_pessoa: int) -> Colaborador:
    return ou_404(await ColaboradorService.get(conn, id_pessoa=id_pessoa))


@router.post("/colaboradores", status_code=201)
async def criar_colaborador(conn: Conn, body: NovoColaborador) -> Colaborador:
    """Cria pessoa + colaborador na mesma transação."""
    _, c = await ColaboradorService.create_com_pessoa(
        conn, body.pessoa.model_dump(exclude_unset=True), body.colaborador.model_dump(exclude_unset=True)
    )
    return c


@router.post("/colaboradores/{id_pessoa}", status_code=201)
async def tornar_colaborador(conn: Conn, id_pessoa: int, body: ColaboradorIn) -> Colaborador:
    return await ColaboradorService.create(conn, {**body.model_dump(), "id_pessoa": id_pessoa})


@router.put("/colaboradores/{id_pessoa}")
async def atualizar_colaborador(conn: Conn, id_pessoa: int, body: ColaboradorIn) -> Colaborador:
    return ou_404(await ColaboradorService.update(conn, body.model_dump(), id_pessoa=id_pessoa))


@router.delete("/colaboradores/{id_pessoa}", status_code=204)
async def remover_colaborador(conn: Conn, id_pessoa: int) -> None:
    ou_404(await ColaboradorService.delete(conn, id_pessoa=id_pessoa))


# Área

@router.get("/areas")
async def listar_areas(conn: Conn) -> list[Area]:
    return await AreaService.list(conn, order_by="nome", limit=1000)


@router.post("/areas", status_code=201)
async def criar_area(conn: Conn, body: AreaIn) -> Area:
    return await AreaService.create(conn, body.model_dump())


@router.put("/areas/{id_area}")
async def atualizar_area(conn: Conn, id_area: int, body: AreaIn) -> Area:
    return ou_404(await AreaService.update(conn, body.model_dump(), id_area=id_area))


@router.delete("/areas/{id_area}", status_code=204)
async def remover_area(conn: Conn, id_area: int) -> None:
    ou_404(await AreaService.delete(conn, id_area=id_area))


# Expertise

@router.get("/expertises")
async def listar_expertises(conn: Conn, id_area: int | None = None) -> list[Expertise]:
    return await ExpertiseService.list(conn, id_area=id_area, order_by="nome", limit=1000)


@router.post("/expertises", status_code=201)
async def criar_expertise(conn: Conn, body: ExpertiseIn) -> Expertise:
    return await ExpertiseService.create(conn, body.model_dump())


@router.put("/expertises/{id_expertise}")
async def atualizar_expertise(conn: Conn, id_expertise: int, body: ExpertiseIn) -> Expertise:
    return ou_404(await ExpertiseService.update(conn, body.model_dump(), id_expertise=id_expertise))


@router.delete("/expertises/{id_expertise}", status_code=204)
async def remover_expertise(conn: Conn, id_expertise: int) -> None:
    ou_404(await ExpertiseService.delete(conn, id_expertise=id_expertise))
