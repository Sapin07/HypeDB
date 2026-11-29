from datetime import date

from psycopg import AsyncConnection

from app.models.atividades import StatusAtividade
from app.models.tarefas import StatusTarefa, Tarefa
from app.services.crud import CrudService
from app.services.db import fetch_all


class TarefaService(CrudService[Tarefa]):
    table, model, pk = "tarefa", Tarefa, ("id_tarefa",)

    @staticmethod
    async def search(
        conn: AsyncConnection,
        *,
        id_atividade: int | None = None,
        id_membro: int | None = None,
        status: StatusTarefa | None = None,
        atrasadas: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Tarefa]:
        return await TarefaService.list(
            conn,
            extra=["prazo < CURRENT_DATE", "status <> 'concluida'"] if atrasadas else [],
            id_atividade=id_atividade,
            id_membro=id_membro,
            status=status,
            order_by="prazo",
            limit=limit,
            offset=offset,
        )

    @staticmethod
    async def concluir(conn: AsyncConnection, id_tarefa: int, data: date | None = None) -> Tarefa | None:
        """status e data_conclusao mudam juntos"""
        data = {"status": StatusTarefa.CONCLUIDA, "data_conclusao": data or date.today()}
        return await TarefaService.update(conn, data, id_tarefa=id_tarefa)

    @staticmethod
    async def carga_membros(
        conn: AsyncConnection, *, de: date | None = None, ate: date | None = None, id_setor: int | None = None
    ) -> list[dict]:
        """Por membro ativo: projetos em aberto, tarefas abertas/atrasadas e concluídas no período.
        Mais atrasadas primeiro, para achar quem está sobrecarregado ou parado."""
        return await fetch_all(conn, _CARGA_MEMBROS, dict(de=de, ate=ate, id_setor=id_setor))

    @staticmethod
    async def progresso_projetos(conn: AsyncConnection, *, status: list[StatusAtividade] | None = None) -> list[dict]:
        """Por projeto: supervisor, tamanho da equipe e andamento das tarefas."""
        return await fetch_all(conn, _PROGRESSO_PROJETOS, dict(status=status))


# SQL das consultas acima

_CARGA_MEMBROS = """
WITH membros AS (
    SELECT m.id_pessoa,
           pe.nome
    FROM membro m
    JOIN pessoa pe ON pe.id_pessoa = m.id_pessoa
    WHERE m.status = 'ativo'
      AND (CAST(%(id_setor)s AS integer) IS NULL
           OR EXISTS (SELECT 1
                      FROM ocupa o
                      WHERE o.id_membro = m.id_pessoa
                        AND o.id_setor = CAST(%(id_setor)s AS integer)
                        AND o.data_fim IS NULL))
),

projetos AS (
    -- Projetos ainda não encerrados em que o membro está inscrito
    SELECT p.id_pessoa,
           COUNT(DISTINCT p.id_atividade) AS projetos
    FROM participacao p
    JOIN atividade a ON a.id_atividade = p.id_atividade
    WHERE a.subtipo = 'PROJETO'
      AND a.status IN ('planejada', 'em_andamento')
      AND p.status NOT IN ('cancelado', 'desistente')
    GROUP BY p.id_pessoa
),

tarefas AS (
    SELECT id_membro AS id_pessoa,
           COUNT(*) FILTER (WHERE status <> 'concluida')                          AS abertas,
           COUNT(*) FILTER (WHERE status <> 'concluida' AND prazo < CURRENT_DATE) AS atrasadas,
           COUNT(*) FILTER (WHERE status = 'concluida'
                              AND (CAST(%(de)s AS date) IS NULL OR data_conclusao >= CAST(%(de)s AS date))
                              AND (CAST(%(ate)s AS date) IS NULL OR data_conclusao <= CAST(%(ate)s AS date)))
                                                                                  AS concluidas
    FROM tarefa
    WHERE id_membro IS NOT NULL
    GROUP BY id_membro
)

SELECT m.id_pessoa,
       m.nome,
       (SELECT string_agg(s.nome, ', ' ORDER BY s.nome)
        FROM ocupa o
        JOIN setor s ON s.id_setor = o.id_setor
        WHERE o.id_membro = m.id_pessoa
          AND o.data_fim IS NULL)          AS setores,
       COALESCE(pr.projetos, 0)            AS projetos,
       COALESCE(t.abertas, 0)              AS abertas,
       COALESCE(t.atrasadas, 0)            AS atrasadas,
       COALESCE(t.concluidas, 0)           AS concluidas
FROM membros m
LEFT JOIN projetos pr ON pr.id_pessoa = m.id_pessoa
LEFT JOIN tarefas t   ON t.id_pessoa = m.id_pessoa
ORDER BY atrasadas DESC, abertas DESC, m.nome;
"""

_PROGRESSO_PROJETOS = """
SELECT a.id_atividade,
       a.nome,
       a.status,
       a.data_inicio,
       a.data_fim,
       -- papel "Supervisor" é quem orienta o projeto
       (SELECT string_agg(pe.nome, ', ' ORDER BY pe.nome)
        FROM participacao p
        JOIN papel pa  ON pa.id_papel = p.id_papel
        JOIN pessoa pe ON pe.id_pessoa = p.id_pessoa
        WHERE p.id_atividade = a.id_atividade
          AND pa.nome = 'Supervisor'
          AND p.status NOT IN ('cancelado', 'desistente'))                   AS supervisor,
       (SELECT COUNT(DISTINCT p.id_pessoa)
        FROM participacao p
        WHERE p.id_atividade = a.id_atividade
          AND p.status NOT IN ('cancelado', 'desistente'))                   AS equipe,
       COUNT(t.id_tarefa)                                                    AS tarefas,
       COUNT(t.id_tarefa) FILTER (WHERE t.status = 'concluida')              AS concluidas,
       COUNT(t.id_tarefa) FILTER (WHERE t.status <> 'concluida'
                                    AND t.prazo < CURRENT_DATE)              AS atrasadas,
       CAST(ROUND(100.0 * COUNT(t.id_tarefa) FILTER (WHERE t.status = 'concluida')
                  / NULLIF(COUNT(t.id_tarefa), 0), 1) AS double precision)   AS pct_concluido
FROM atividade a
LEFT JOIN tarefa t ON t.id_atividade = a.id_atividade
WHERE a.subtipo = 'PROJETO'
  AND (CAST(%(status)s AS status_atividade[]) IS NULL
       OR a.status = ANY(CAST(%(status)s AS status_atividade[])))
GROUP BY a.id_atividade
ORDER BY a.data_inicio DESC, a.nome;
"""
