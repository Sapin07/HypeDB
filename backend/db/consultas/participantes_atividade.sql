-- origem: app/services/participacoes.py :: ParticipacaoService.participantes_atividade
SELECT p.id_participacao,
       p.data_inscricao,
       pe.id_pessoa,
       pe.nome,
       pe.email,
       CASE WHEN m.id_pessoa IS NOT NULL AND c.id_pessoa IS NOT NULL THEN 'membro_e_colaborador'
            WHEN m.id_pessoa IS NOT NULL                              THEN 'membro'
            WHEN c.id_pessoa IS NOT NULL                              THEN 'colaborador'
            ELSE 'externo'
       END                                     AS categoria,
       p.id_papel,
       pa.nome                                 AS papel,
       p.status,
       p.presente,
       CAST(p.horas AS double precision)       AS horas,
       CAST(p.frequencia AS double precision)  AS frequencia,
       p.concluiu
FROM participacao p
JOIN pessoa pe        ON pe.id_pessoa = p.id_pessoa
JOIN papel pa         ON pa.id_papel = p.id_papel
LEFT JOIN membro m    ON m.id_pessoa = pe.id_pessoa
LEFT JOIN colaborador c ON c.id_pessoa = pe.id_pessoa
WHERE p.id_atividade = CAST(%(id_atividade)s AS integer)
ORDER BY pe.nome, pe.id_pessoa, p.id_papel
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
