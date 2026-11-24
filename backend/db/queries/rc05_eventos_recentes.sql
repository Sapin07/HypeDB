-- RC05 - Eventos do mais recente ao menos recente, com a contagem de participantes
-- Objetivo : listar os eventos em ordem cronológica decrescente e quantas pessoas participaram de
--            cada um, separando membros, colaboradores e externos.
-- Parâmetros (todos opcionais; NULL = sem filtro), exceto limit e offset, que têm padrão no model:
--   de, ate : período. O evento entra se o intervalo data_inicio..COALESCE(data_fim, data_inicio)
--             cruza o período (inclusivo).
--   status  : status do evento (planejada, em_andamento, concluida, cancelada).
--   limit   : quantas linhas devolver.
--   offset  : quantas linhas pular, para paginar.
-- Tabelas  : evento, atividade, participacao, membro, colaborador.
-- Regras   : só atividades do tipo evento. Participante é uma pessoa distinta com participação válida
--            (status diferente de cancelado e desistente); duas linhas da mesma pessoa contam uma
--            vez. Quem é membro e colaborador ao mesmo tempo conta em membros e em colaboradores,
--            então a soma dos três pode passar de participantes. Externo é quem não é nem membro nem
--            colaborador. Evento sem participantes tem tudo zerado. Ordem: data de início
--            decrescente e depois id decrescente.

WITH eventos AS (
    SELECT a.id_atividade,
           a.nome,
           e.tipo_evento,
           e.capacidade,
           a.data_inicio,
           a.data_fim,
           a.status
    FROM evento e
    JOIN atividade a ON a.id_atividade = e.id_atividade
    WHERE (CAST(%(status)s AS status_atividade) IS NULL
           OR a.status = CAST(%(status)s AS status_atividade))
      AND (CAST(%(de)s AS date) IS NULL
           OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL
           OR a.data_inicio <= CAST(%(ate)s AS date))
),

participantes AS (
    -- Pessoas distintas com participação válida em cada evento
    SELECT DISTINCT p.id_atividade,
                    p.id_pessoa
    FROM participacao p
    JOIN eventos ev ON ev.id_atividade = p.id_atividade
    WHERE p.status NOT IN ('cancelado', 'desistente')
),

classificados AS (
    SELECT pt.id_atividade,
           pt.id_pessoa,
           EXISTS (SELECT 1 FROM membro m WHERE m.id_pessoa = pt.id_pessoa)      AS eh_membro,
           EXISTS (SELECT 1 FROM colaborador c WHERE c.id_pessoa = pt.id_pessoa) AS eh_colaborador
    FROM participantes pt
),

resumo AS (
    SELECT id_atividade,
           COUNT(*)                                                 AS participantes,
           COUNT(*) FILTER (WHERE eh_membro)                        AS membros,
           COUNT(*) FILTER (WHERE eh_colaborador)                   AS colaboradores,
           COUNT(*) FILTER (WHERE NOT eh_membro AND NOT eh_colaborador) AS externos
    FROM classificados
    GROUP BY id_atividade
)

SELECT ev.id_atividade,
       ev.nome,
       ev.tipo_evento,
       ev.capacidade,
       ev.data_inicio,
       ev.data_fim,
       ev.status,
       COALESCE(r.participantes, 0)  AS participantes,
       COALESCE(r.membros, 0)        AS membros,
       COALESCE(r.colaboradores, 0)  AS colaboradores,
       COALESCE(r.externos, 0)       AS externos
FROM eventos ev
LEFT JOIN resumo r ON r.id_atividade = ev.id_atividade
ORDER BY ev.data_inicio DESC, ev.id_atividade DESC
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
