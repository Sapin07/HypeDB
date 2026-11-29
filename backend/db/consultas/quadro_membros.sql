-- origem: app/services/pessoa.py :: MembroService.quadro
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
