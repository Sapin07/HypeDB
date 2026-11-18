from datetime import date

from app.models.setores import Cargo, Ocupa, Setor
from app.services.crud import CrudService
from psycopg import AsyncConnection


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
    async def encerrar(
        conn: AsyncConnection, id_membro: int, id_setor: int, data_inicio: date, data_fim: date
    ) -> Ocupa | None:
        return await OcupaService.update(
            conn, {"data_fim": data_fim}, id_membro=id_membro, id_setor=id_setor, data_inicio=data_inicio
        )
