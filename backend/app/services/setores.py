from datetime import date, timedelta
from typing import Literal

from psycopg import AsyncConnection

from app.models.setores import Cargo, Ocupa, Setor
from app.services.crud import CrudService
from app.services.db import fetch_all


class SetorService(CrudService[Setor]):
    table, model, pk = "setor", Setor, ("id_setor",)


class CargoService(CrudService[Cargo]):
    table, model, pk = "cargo", Cargo, ("id_cargo",)


class OcupaService(CrudService[Ocupa]):
    table, model, pk = "ocupa", Ocupa, ("id_membro", "id_setor", "data_inicio")

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        id_setor: int | None = None,
        id_membro: int | None = None,
        id_cargo: int | None = None,
        apenas_ativas: bool = True,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Ocupa]:
        """apenas_ativas=False traz o histórico, mais recente primeiro"""
        return await OcupaService.list(
            conn,
            extra=["data_fim IS NULL"] if apenas_ativas else [],
            id_setor=id_setor,
            id_membro=id_membro,
            id_cargo=id_cargo,
            order_by="data_inicio",
            desc=True,
            limit=limit,
            offset=offset,
        )

    @staticmethod
    async def atuacao_por_cargo(
        conn: AsyncConnection,
        *,
        de: date | None = None,
        ate: date | None = None,
        id_setor: int | None = None,
        id_cargo: int | None = None,
        ordem: Literal["mais", "menos"] = "mais",
        limite: int = 5,
    ) -> list[dict]:
        """Por setor e cargo, quem mais (ou menos) tempo ocupou o cargo no período (`dias_no_cargo`).
        Sem `ate`, cargo aberto conta até hoje; `limite` é por setor e cargo."""
        params = dict(de=de, ate=ate, id_setor=id_setor, id_cargo=id_cargo, ordem=ordem, limite=limite)
        return await fetch_all(conn, _ATUACAO_POR_CARGO, params)

    @staticmethod
    async def encerrar(
        conn: AsyncConnection, id_membro: int, id_setor: int, data_inicio: date, data_fim: date
    ) -> Ocupa | None:
        return await OcupaService.update(
            conn, {"data_fim": data_fim}, id_membro=id_membro, id_setor=id_setor, data_inicio=data_inicio
        )


    @staticmethod
    async def transferir(
        conn: AsyncConnection,
        id_membro: int,
        id_setor: int,
        data_inicio: date,
        *,
        novo_setor: int,
        novo_cargo: int,
        data: date,
    ) -> Ocupa:

        atual = await OcupaService.get(conn, id_membro=id_membro, id_setor=id_setor, data_inicio=data_inicio)
        if not atual or atual.data_fim is not None:
            raise ValueError("só dá para transferir a partir de um cargo em aberto")
        if data <= data_inicio:
            raise ValueError("a transferência precisa ser depois do início do cargo atual")
        async with conn.transaction():
            await OcupaService.encerrar(conn, id_membro, id_setor, data_inicio, data - timedelta(days=1))
            return await OcupaService.create(
                conn, {"id_membro": id_membro, "id_setor": novo_setor, "id_cargo": novo_cargo, "data_inicio": data}
            )


# SQL das consultas acima

_ATUACAO_POR_CARGO = """
WITH limites AS (
    SELECT CAST(%(de)s AS date)                          AS de,
           COALESCE(CAST(%(ate)s AS date), CURRENT_DATE) AS ate
),

trechos AS (
    -- Cada período do ocupa, recortado pelo período pedido
    SELECT o.id_membro,
           o.id_setor,
           o.id_cargo,
           GREATEST(o.data_inicio, COALESCE(l.de, o.data_inicio)) AS inicio,
           LEAST(COALESCE(o.data_fim, l.ate), l.ate)              AS fim
    FROM ocupa o
    CROSS JOIN limites l
    WHERE (CAST(%(id_setor)s AS integer) IS NULL
           OR o.id_setor = CAST(%(id_setor)s AS integer))
      AND (CAST(%(id_cargo)s AS integer) IS NULL
           OR o.id_cargo = CAST(%(id_cargo)s AS integer))
),

dias AS (
    SELECT id_setor,
           id_cargo,
           id_membro,
           SUM(fim - inicio + 1) AS dias_no_cargo
    FROM trechos
    WHERE fim >= inicio
    GROUP BY id_setor, id_cargo, id_membro
),

com_chave AS (
    -- chave maior significa "mais à frente" no sentido pedido
    SELECT d.id_setor,
           s.nome AS setor,
           d.id_cargo,
           c.nome AS cargo,
           d.id_membro AS id_pessoa,
           pe.nome,
           d.dias_no_cargo,
           CASE WHEN CAST(%(ordem)s AS text) = 'menos'
                THEN -d.dias_no_cargo
                ELSE d.dias_no_cargo
           END AS chave
    FROM dias d
    JOIN setor s   ON s.id_setor = d.id_setor
    JOIN cargo c   ON c.id_cargo = d.id_cargo
    JOIN pessoa pe ON pe.id_pessoa = d.id_membro
),

ranking AS (
    SELECT id_setor,
           setor,
           id_cargo,
           cargo,
           id_pessoa,
           nome,
           dias_no_cargo,
           RANK()       OVER (PARTITION BY id_setor, id_cargo ORDER BY chave DESC)                  AS posicao,
           ROW_NUMBER() OVER (PARTITION BY id_setor, id_cargo ORDER BY chave DESC, nome, id_pessoa) AS linha
    FROM com_chave
)

SELECT id_setor,
       setor,
       id_cargo,
       cargo,
       posicao,
       id_pessoa,
       nome,
       dias_no_cargo
FROM ranking
WHERE linha <= CAST(%(limite)s AS integer)
ORDER BY id_setor, id_cargo, linha;
"""
