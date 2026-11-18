from datetime import date
from typing import Literal

from app.models.pessoa import (
    Area,
    Colaborador,
    Expertise,
    Membro,
    Pessoa,
    PessoaExpertise,
    StatusMembro,
)
from app.services.crud import CrudService
from psycopg import AsyncConnection


class PessoaService(CrudService[Pessoa]):
    table, model, pk = "pessoa", Pessoa, ("id_pessoa",)

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        q: str | None = None,
        tipo: Literal["membro", "colaborador"] | None = None,
        status: StatusMembro | None = None,
        cidade: str | None = None,
        id_expertise: int | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Pessoa]:
        """q busca em nome/email, status != none implica membro."""
        extra, params = [], []
        # gambiarra maldita
        if q:
            extra.append("(nome ILIKE %s OR email ILIKE %s)")
            params += [f"%{q}%"] * 2
        if status:
            extra.append(
                "id_pessoa IN (SELECT id_pessoa FROM membro WHERE status = %s)"
            )
            params.append(status)
        elif tipo == "membro":
            extra.append("id_pessoa IN (SELECT id_pessoa FROM membro)")
        if tipo == "colaborador":
            extra.append("id_pessoa IN (SELECT id_pessoa FROM colaborador)")
        if id_expertise:
            extra.append(
                "id_pessoa IN (SELECT id_pessoa FROM pessoa_expertise WHERE id_expertise = %s)"
            )
            params.append(id_expertise)
        return await PessoaService.list(
            conn,
            extra=extra,
            params=params,
            cidade=cidade,
            order_by="nome",
            limit=limit,
            offset=offset,
        )


class MembroService(CrudService[Membro]):
    table, model, pk = "membro", Membro, ("id_pessoa",)

    @staticmethod
    async def create_com_pessoa(
        conn: AsyncConnection, pessoa: dict, membro: dict
    ) -> tuple[Pessoa, Membro]:
        async with conn.transaction():
            p = await PessoaService.create(conn, pessoa)
            return p, await MembroService.create(
                conn, {**membro, "id_pessoa": p.id_pessoa}
            )

    @staticmethod
    async def desligar(
        conn: AsyncConnection,
        id_pessoa: int,
        data_saida: date,
        motivo: str | None = None,
    ) -> Membro | None:
        data = {
            "status": StatusMembro.EX_MEMBRO,
            "data_saida": data_saida,
            "motivo_saida": motivo,
        }
        return await MembroService.update(conn, data, id_pessoa=id_pessoa)


class ColaboradorService(CrudService[Colaborador]):
    table, model, pk = "colaborador", Colaborador, ("id_pessoa",)

    @staticmethod
    async def create_com_pessoa(
        conn: AsyncConnection, pessoa: dict, colaborador: dict
    ) -> tuple[Pessoa, Colaborador]:
        async with conn.transaction():
            p = await PessoaService.create(conn, pessoa)
            return p, await ColaboradorService.create(
                conn, {**colaborador, "id_pessoa": p.id_pessoa}
            )


class AreaService(CrudService[Area]):
    table, model, pk = "area", Area, ("id_area",)


class ExpertiseService(CrudService[Expertise]):
    table, model, pk = "expertise", Expertise, ("id_expertise",)


class PessoaExpertiseService(CrudService[PessoaExpertise]):
    table, model, pk = (
        "pessoa_expertise",
        PessoaExpertise,
        ("id_pessoa", "id_expertise"),
    )
