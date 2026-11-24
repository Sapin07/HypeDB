-- RC02 - Os X que mais participaram
-- Objetivo : ranking das pessoas com mais participações, presenças ou horas num recorte de atividades.
-- Parâmetros (todos opcionais; NULL = sem filtro), exceto metrica e limite, que têm padrão no model:
--   id_atividade : uma atividade específica.
--   subtipo      : tipo de atividade (EVENTO, REUNIAO, ATIVIDADE_SETOR, PROJETO, OFERECIMENTO_AEX).
--   id_setor     : atividades desse setor, ou seja, as reuniões do setor e as atividades de setor.
--   de, ate      : período. A atividade entra se o intervalo data_inicio..COALESCE(data_fim, data_inicio)
--                  cruza o período (inclusivo).
--   metrica      : participacoes, presencas ou horas. É a coluna valor, que ordena o ranking.
--   limite       : quantas linhas devolver.
-- Tabelas  : atividade, reuniao, atividade_setor, participacao, pessoa.
-- Regras   : só entra participação válida, isto é, com status diferente de cancelado e desistente.
--            Participações e presenças contam atividades distintas (dois papéis na mesma atividade
--            contam uma vez); horas soma todas as linhas. Presença é presente verdadeiro.
--            Quem estava inscrito mas ausente tem participação e não tem presença.
--            A posição é um RANK (empatados dividem a posição e a seguinte pula); dentro do empate
--            a ordem é o nome e depois o id. O limite corta linhas, mesmo no meio de um empate.
--            Vale para qualquer pessoa, sendo membro, colaboradora ou externa.

WITH recorte AS (
    -- Atividades que passam nos filtros de atividade, tipo, setor e período
    SELECT a.id_atividade
    FROM atividade a
    WHERE (CAST(%(id_atividade)s AS integer) IS NULL
           OR a.id_atividade = CAST(%(id_atividade)s AS integer))
      AND (CAST(%(subtipo)s AS subtipo_atividade) IS NULL
           OR a.subtipo = CAST(%(subtipo)s AS subtipo_atividade))
      AND (CAST(%(id_setor)s AS integer) IS NULL
           OR EXISTS (SELECT 1
                      FROM reuniao r
                      WHERE r.id_atividade = a.id_atividade
                        AND r.id_setor = CAST(%(id_setor)s AS integer))
           OR EXISTS (SELECT 1
                      FROM atividade_setor s
                      WHERE s.id_atividade = a.id_atividade
                        AND s.id_setor = CAST(%(id_setor)s AS integer)))
      AND (CAST(%(de)s AS date) IS NULL
           OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
      AND (CAST(%(ate)s AS date) IS NULL
           OR a.data_inicio <= CAST(%(ate)s AS date))
),

participacoes_validas AS (
    SELECT p.id_pessoa,
           p.id_atividade,
           p.presente,
           p.horas
    FROM participacao p
    JOIN recorte r ON r.id_atividade = p.id_atividade
    WHERE p.status NOT IN ('cancelado', 'desistente')
),

por_pessoa AS (
    SELECT id_pessoa,
           COUNT(DISTINCT id_atividade)                                 AS participacoes,
           COUNT(DISTINCT id_atividade) FILTER (WHERE presente IS TRUE) AS presencas,
           COALESCE(SUM(horas), 0)                                      AS horas
    FROM participacoes_validas
    GROUP BY id_pessoa
),

com_valor AS (
    -- valor é a métrica escolhida
    SELECT pp.id_pessoa,
           pe.nome,
           pp.participacoes,
           pp.presencas,
           pp.horas,
           CASE CAST(%(metrica)s AS text)
                WHEN 'presencas' THEN CAST(pp.presencas AS double precision)
                WHEN 'horas'     THEN CAST(pp.horas AS double precision)
                ELSE CAST(pp.participacoes AS double precision)
           END AS valor
    FROM por_pessoa pp
    JOIN pessoa pe ON pe.id_pessoa = pp.id_pessoa
),

ranking AS (
    SELECT id_pessoa,
           nome,
           participacoes,
           presencas,
           horas,
           valor,
           RANK()       OVER (ORDER BY valor DESC)                  AS posicao,
           ROW_NUMBER() OVER (ORDER BY valor DESC, nome, id_pessoa) AS linha
    FROM com_valor
)

SELECT posicao,
       id_pessoa,
       nome,
       valor,
       participacoes,
       presencas,
       CAST(horas AS double precision) AS horas
FROM ranking
WHERE linha <= CAST(%(limite)s AS integer)
ORDER BY linha;
