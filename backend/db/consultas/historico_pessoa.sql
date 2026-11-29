-- origem: app/services/participacoes.py :: ParticipacaoService.historico_pessoa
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
