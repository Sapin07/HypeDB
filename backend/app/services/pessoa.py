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
from app.services.db import execute, fetch_all
from app.services.setores import OcupaService


class PessoaService(CrudService[Pessoa]):
    table, model, pk = "pessoa", Pessoa, ("id_pessoa",)

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        q: str | None = None,
        tipo: Literal["membro", "colaborador", "externo"] | None = None,
        status: StatusMembro | None = None,
        cidade: str | None = None,
        id_expertise: int | None = None,
        sem_membros_atuais: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Pessoa]:
        """q busca em nome/email, status != none implica membro; externo = nem membro nem colaborador.
        sem_membros_atuais tira quem é membro hoje (ex-membro continua)."""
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
        if sem_membros_atuais:
            extra.append("id_pessoa NOT IN (SELECT id_pessoa FROM membro WHERE status <> 'ex-membro')")
        if tipo == "externo":
            extra.append(
                "id_pessoa NOT IN (SELECT id_pessoa FROM membro UNION SELECT id_pessoa FROM colaborador)"
            )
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
    async def quadro(
        conn: AsyncConnection,
        *,
        id_setor: int | None = None,
        id_cargo: int | None = None,
        status: StatusMembro | None = None,
        q: str | None = None,
        limit: int = 200,
        offset: int = 0,
    ) -> list[dict]:
        """Membros com os setores/cargos que ocupam hoje (`setores`, lista).
        id_setor/id_cargo: só quem ocupa aquele setor/cargo agora; q busca em nome/email/nusp."""
        params = dict(id_setor=id_setor, id_cargo=id_cargo, status=status, q=q, limit=limit, offset=offset)
        return await fetch_all(conn, _QUADRO_MEMBROS, params)

    @staticmethod
    async def create_com_pessoa(
        conn: AsyncConnection, pessoa: dict, membro: dict, ocupa: dict
    ) -> tuple[Pessoa, Membro]:
        """Pessoa + membro + cargo inicial (começa na data de entrada): todo membro tem setor."""
        async with conn.transaction():
            p = await PessoaService.create(conn, pessoa)
            m = await MembroService.create(conn, {**membro, "id_pessoa": p.id_pessoa})
            await OcupaService.create(
                conn, {**ocupa, "id_membro": p.id_pessoa, "data_inicio": m.data_entrada}
            )
            return p, m

    @staticmethod
    async def desligar(
        conn: AsyncConnection,
        id_pessoa: int,
        data_saida: date,
        motivo: str | None = None,
    ) -> Membro | None:
        """Vira ex-membro e encerra na data de saída os cargos em aberto, na mesma transação."""
        data = {
            "status": StatusMembro.EX_MEMBRO,
            "data_saida": data_saida,
            "motivo_saida": motivo,
        }
        async with conn.transaction():
            await execute(
                conn,
                "UPDATE ocupa SET data_fim = %s WHERE id_membro = %s AND data_fim IS NULL",
                (data_saida, id_pessoa),
            )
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

_QUADRO_MEMBROS = """
WITH ocupa_ativo AS (
    -- Cargos em aberto, com nome do setor e do cargo
    SELECT o.id_membro,
           o.id_setor,
           s.nome AS setor,
           o.id_cargo,
           c.nome AS cargo,
           o.data_inicio
    FROM ocupa o
    JOIN setor s ON s.id_setor = o.id_setor
    JOIN cargo c ON c.id_cargo = o.id_cargo
    WHERE o.data_fim IS NULL
)

SELECT m.id_pessoa,
       pe.nome,
       pe.email,
       pe.telefone,
       m.nusp,
       m.curso_graduacao,
       m.status,
       m.data_entrada,
       COALESCE((SELECT json_agg(json_build_object('id_setor', oa.id_setor,
                                                   'setor', oa.setor,
                                                   'id_cargo', oa.id_cargo,
                                                   'cargo', oa.cargo,
                                                   'data_inicio', oa.data_inicio)
                                 ORDER BY oa.id_cargo, oa.setor)
                 FROM ocupa_ativo oa
                 WHERE oa.id_membro = m.id_pessoa),
                CAST('[]' AS json)) AS setores
FROM membro m
JOIN pessoa pe ON pe.id_pessoa = m.id_pessoa
WHERE (CAST(%(status)s AS status_membro) IS NULL
       OR m.status = CAST(%(status)s AS status_membro))
  AND (CAST(%(q)s AS text) IS NULL
       OR pe.nome ILIKE '%%' || CAST(%(q)s AS text) || '%%'
       OR pe.email ILIKE '%%' || CAST(%(q)s AS text) || '%%'
       OR m.nusp ILIKE '%%' || CAST(%(q)s AS text) || '%%')
  AND (CAST(%(id_setor)s AS integer) IS NULL
       OR EXISTS (SELECT 1 FROM ocupa_ativo oa
                  WHERE oa.id_membro = m.id_pessoa AND oa.id_setor = CAST(%(id_setor)s AS integer)))
  AND (CAST(%(id_cargo)s AS integer) IS NULL
       OR EXISTS (SELECT 1 FROM ocupa_ativo oa
                  WHERE oa.id_membro = m.id_pessoa AND oa.id_cargo = CAST(%(id_cargo)s AS integer)))
ORDER BY pe.nome, m.id_pessoa
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
"""
