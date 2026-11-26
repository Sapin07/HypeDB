from datetime import date
from typing import Literal

from psycopg import AsyncConnection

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
from app.services.db import fetch_all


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

    @staticmethod
    async def por_expertise(
        conn: AsyncConnection,
        *,
        id_area: int | None = None,
        id_expertise: int | None = None,
        vinculo: Literal["membro", "colaborador"] | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        """Membros e colaboradores com expertise da área (ou a expertise), nível decrescente.
        Externos ficam de fora; ex-membro só aparece se ainda for colaborador."""
        if id_area is None and id_expertise is None:
            raise ValueError("informe id_area ou id_expertise")
        params = dict(id_area=id_area, id_expertise=id_expertise, vinculo=vinculo, limit=limit, offset=offset)
        return await fetch_all(conn, _POR_EXPERTISE, params)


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


# SQL das consultas acima

_POR_EXPERTISE = """
SELECT pe.id_pessoa,
       pe.nome,
       CASE WHEN vm.eh_membro AND vc.eh_colaborador THEN 'membro_e_colaborador'
            WHEN vm.eh_membro                       THEN 'membro'
            ELSE 'colaborador'
       END          AS categoria,
       ex.id_expertise,
       ex.nome      AS expertise,
       ar.id_area,
       ar.nome      AS area,
       px.nivel
FROM pessoa_expertise px
JOIN expertise ex ON ex.id_expertise = px.id_expertise
JOIN area ar      ON ar.id_area = ex.id_area
JOIN pessoa pe    ON pe.id_pessoa = px.id_pessoa
CROSS JOIN LATERAL (
    -- Membro atual (ex-membro não conta) e colaborador, calculados uma vez por pessoa
    SELECT EXISTS (SELECT 1
                   FROM membro m
                   WHERE m.id_pessoa = pe.id_pessoa
                     AND m.status <> 'ex-membro') AS eh_membro
) vm
CROSS JOIN LATERAL (
    SELECT EXISTS (SELECT 1
                   FROM colaborador c
                   WHERE c.id_pessoa = pe.id_pessoa) AS eh_colaborador
) vc
WHERE (vm.eh_membro OR vc.eh_colaborador)
  AND (CAST(%(id_area)s AS integer) IS NULL
       OR ex.id_area = CAST(%(id_area)s AS integer))
  AND (CAST(%(id_expertise)s AS integer) IS NULL
       OR ex.id_expertise = CAST(%(id_expertise)s AS integer))
  AND (CAST(%(vinculo)s AS text) IS NULL
       OR (CAST(%(vinculo)s AS text) = 'membro' AND vm.eh_membro)
       OR (CAST(%(vinculo)s AS text) = 'colaborador' AND vc.eh_colaborador))
ORDER BY px.nivel DESC NULLS LAST, pe.nome, pe.id_pessoa, ex.id_expertise
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
"""
