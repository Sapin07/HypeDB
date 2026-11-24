-- RC09 - Dashboard de impacto da extensão
-- Objetivo : por oferecimento de AEX, a classificação dos feedbacks (positivo, neutro, negativo),
--            a nota média, as pessoas da comunidade atendidas e a taxa de conclusão.
-- Parâmetros (todos opcionais; NULL = sem filtro):
--   de, ate : período. O oferecimento entra se o intervalo data_inicio..COALESCE(data_fim, data_inicio)
--             cruza o período. O filtro vale para o oferecimento: os feedbacks dele entram todos.
--   id_ae   : restringe a uma Atividade de Extensão (por exemplo, só as edições de uma AEX).
-- Tabelas  : oferecimento_aex, atividade, atividade_extensao, feedback, participacao, papel, membro.
-- Regras   :
--   * Faixas da nota (escala de 0 a 10): 7 ou mais é positivo, 5 e 6 é neutro, 4 ou menos é
--     negativo. Nota nula é ignorada (fora das contagens e da média). O corte existe só aqui,
--     porque indicadores são calculados e nunca armazenados (RN07).
--   * Participante é quem tem o papel Participante (quem assiste ao curso; sem diferenciar
--     maiúsculas e espaços) e inscrição não cancelada. Quem desistiu continua contando como
--     inscrito, já que a taxa de conclusão é concluintes sobre inscritos. A equipe que constrói a
--     AEX (papel ParticipanteAEX), os tutores, os palestrantes e os patrocinadores não entram.
--   * Comunidade atendida: participantes que não são membros do Hype.
--   * Percentuais vão de 0 a 100 e são nulos quando o denominador é zero.

WITH oferecimentos AS (
    -- Oferecimentos que passam nos filtros, com os dados da atividade e da AEX
    SELECT a.id_atividade,
           a.nome,
           a.data_inicio,
           a.data_fim,
           a.status,
           o.periodo,
           o.vagas,
           o.carga_horaria,
           ae.id_ae,
           ae.sigla,
           ae.nome AS nome_ae
    FROM oferecimento_aex o
    JOIN atividade a           ON a.id_atividade = o.id_atividade
    JOIN atividade_extensao ae ON ae.id_ae = o.id_ae
    WHERE (CAST(%(id_ae)s AS integer) IS NULL OR o.id_ae = CAST(%(id_ae)s AS integer))
      AND (CAST(%(de)s AS date) IS NULL OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL OR a.data_inicio <= CAST(%(ate)s AS date))
),

feedback_por_faixa AS (
    -- Feedbacks com nota, cada um com a sua faixa
    SELECT f.id_atividade,
           f.nota,
           CASE WHEN f.nota >= 7 THEN 'positivo'
                WHEN f.nota >= 5 THEN 'neutro'
                ELSE 'negativo'
           END AS faixa
    FROM feedback f
    WHERE f.nota IS NOT NULL
),

resumo_feedback AS (
    SELECT id_atividade,
           COUNT(*)                                   AS total_feedbacks,
           AVG(nota)                                  AS nota_media,
           COUNT(*) FILTER (WHERE faixa = 'positivo') AS positivos,
           COUNT(*) FILTER (WHERE faixa = 'neutro')   AS neutros,
           COUNT(*) FILTER (WHERE faixa = 'negativo') AS negativos
    FROM feedback_por_faixa
    GROUP BY id_atividade
),

inscritos AS (
    -- Uma linha por pessoa inscrita como Participante, o público do curso (inscrição não cancelada)
    SELECT p.id_atividade,
           p.id_pessoa,
           BOOL_OR(p.concluiu IS TRUE) AS concluiu,
           EXISTS (SELECT 1 FROM membro m WHERE m.id_pessoa = p.id_pessoa) AS eh_membro
    FROM participacao p
    JOIN papel pa ON pa.id_papel = p.id_papel
    WHERE lower(replace(pa.nome, ' ', '')) = 'participante'
      AND p.status <> 'cancelado'
    GROUP BY p.id_atividade, p.id_pessoa
),

resumo_inscritos AS (
    SELECT id_atividade,
           COUNT(*)                              AS participantes,
           COUNT(*) FILTER (WHERE NOT eh_membro) AS comunidade_atendida,
           COUNT(*) FILTER (WHERE concluiu)      AS concluintes
    FROM inscritos
    GROUP BY id_atividade
)

SELECT o.id_atividade,
       o.nome,
       o.id_ae,
       o.sigla,
       o.nome_ae,
       o.periodo,
       o.data_inicio,
       o.data_fim,
       o.status,
       o.vagas,
       CAST(o.carga_horaria AS double precision) AS carga_horaria,
       COALESCE(f.total_feedbacks, 0)            AS total_feedbacks,
       CAST(f.nota_media AS double precision)    AS nota_media,
       CAST(100.0 * f.positivos / NULLIF(f.total_feedbacks, 0) AS double precision) AS pct_positivo,
       CAST(100.0 * f.neutros   / NULLIF(f.total_feedbacks, 0) AS double precision) AS pct_neutro,
       CAST(100.0 * f.negativos / NULLIF(f.total_feedbacks, 0) AS double precision) AS pct_negativo,
       COALESCE(r.participantes, 0)              AS participantes,
       COALESCE(r.comunidade_atendida, 0)        AS comunidade_atendida,
       COALESCE(r.concluintes, 0)                AS concluintes,
       CAST(100.0 * r.concluintes / NULLIF(r.participantes, 0) AS double precision) AS pct_conclusao
FROM oferecimentos o
LEFT JOIN resumo_feedback f  ON f.id_atividade = o.id_atividade
LEFT JOIN resumo_inscritos r ON r.id_atividade = o.id_atividade
ORDER BY o.data_inicio DESC, o.id_atividade;
