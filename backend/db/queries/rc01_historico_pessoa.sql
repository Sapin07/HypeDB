-- RC01 - Histórico de participação de uma pessoa
-- Objetivo : o recorte de participação de uma pessoa em cada atividade ou projeto, com filtros.
-- Parâmetros:
--   id_pessoa : (obrigatório) a pessoa.
--   subtipo   : (opcional) tipo de atividade (EVENTO, REUNIAO, ATIVIDADE_SETOR, PROJETO,
--               OFERECIMENTO_AEX).
--   id_papel  : (opcional) papel exercido na participação.
--   de, ate   : (opcionais) período. A atividade entra se o intervalo data_inicio..COALESCE(data_fim,
--               data_inicio) cruza o período (inclusivo).
--   limit     : quantas linhas devolver (o padrão vem do model de parâmetros).
--   offset    : quantas linhas pular, para paginar.
-- Tabelas  : participacao, atividade, papel.
-- Regras   : é um histórico, então traz todas as participações da pessoa, inclusive as canceladas e as
--            desistências; a coluna status diz qual é. Duas linhas na mesma atividade (papéis
--            diferentes) aparecem como duas linhas. Ordem: atividade mais recente primeiro (pela
--            data de início), depois o id da participação. Pessoa inexistente ou sem participação
--            devolve lista vazia.

SELECT p.id_participacao,
       a.id_atividade,
       a.nome                                  AS atividade,
       a.subtipo,
       a.data_inicio,
       a.data_fim,
       a.status                                AS status_atividade,
       p.id_papel,
       pa.nome                                 AS papel,
       p.status,
       p.data_inscricao,
       p.presente,
       CAST(p.horas AS double precision)       AS horas,
       CAST(p.frequencia AS double precision)  AS frequencia,
       p.concluiu
FROM participacao p
JOIN atividade a ON a.id_atividade = p.id_atividade
JOIN papel pa    ON pa.id_papel = p.id_papel
WHERE p.id_pessoa = CAST(%(id_pessoa)s AS integer)
  AND (CAST(%(subtipo)s AS subtipo_atividade) IS NULL
       OR a.subtipo = CAST(%(subtipo)s AS subtipo_atividade))
  AND (CAST(%(id_papel)s AS integer) IS NULL
       OR p.id_papel = CAST(%(id_papel)s AS integer))
  AND (CAST(%(de)s AS date) IS NULL
       OR COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date))
  AND (CAST(%(ate)s AS date) IS NULL
       OR a.data_inicio <= CAST(%(ate)s AS date))
ORDER BY a.data_inicio DESC, p.id_participacao
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
