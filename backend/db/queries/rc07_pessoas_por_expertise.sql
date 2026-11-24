-- RC07 - Colaboradores e membros por área ou expertise
-- Objetivo : dada uma área ou uma expertise, listar os colaboradores e os membros que a possuem, com o
--            respectivo nível.
-- Parâmetros (o model exige id_area ou id_expertise; os demais são opcionais):
--   id_area      : uma área (devolve as expertises dela).
--   id_expertise : uma expertise. Com os dois, vale a interseção (a expertise precisa ser da área).
--   vinculo      : membro ou colaborador, no sentido de "tem esse vínculo". Quem é membro e
--                  colaborador entra nos dois filtros.
--   limit        : quantas linhas devolver (o padrão vem do model de parâmetros).
--   offset       : quantas linhas pular, para paginar.
-- Tabelas  : pessoa_expertise, expertise, area, pessoa, membro, colaborador.
-- Regras   : só aparece quem é membro ou colaborador; externo fica de fora. Ex-membro (status
--            ex-membro) não conta como membro, mas conta se ainda for colaborador. Membro inativo
--            continua aparecendo. A categoria é membro, colaborador ou membro_e_colaborador. Uma
--            pessoa com mais de uma expertise da área aparece uma vez por expertise. Ordem: nível
--            decrescente com os níveis nulos (não informados) por último, depois nome, id da pessoa
--            e id da expertise.

SELECT pe.id_pessoa,
       pe.nome,
       CASE WHEN vm.eh_membro AND vc.eh_colaborador THEN 'membro_e_colaborador'
            WHEN vm.eh_membro                       THEN 'membro'
            ELSE 'colaborador'
       END          AS categoria,
       ex.id_expertise,
       ex.nome      AS expertise,
       ar.id_area,
       ar.nome      AS area,
       px.nivel
FROM pessoa_expertise px
JOIN expertise ex ON ex.id_expertise = px.id_expertise
JOIN area ar      ON ar.id_area = ex.id_area
JOIN pessoa pe    ON pe.id_pessoa = px.id_pessoa
CROSS JOIN LATERAL (
    -- Membro atual (ex-membro não conta) e colaborador, calculados uma vez por pessoa
    SELECT EXISTS (SELECT 1
                   FROM membro m
                   WHERE m.id_pessoa = pe.id_pessoa
                     AND m.status <> 'ex-membro') AS eh_membro
) vm
CROSS JOIN LATERAL (
    SELECT EXISTS (SELECT 1
                   FROM colaborador c
                   WHERE c.id_pessoa = pe.id_pessoa) AS eh_colaborador
) vc
WHERE (vm.eh_membro OR vc.eh_colaborador)
  AND (CAST(%(id_area)s AS integer) IS NULL
       OR ex.id_area = CAST(%(id_area)s AS integer))
  AND (CAST(%(id_expertise)s AS integer) IS NULL
       OR ex.id_expertise = CAST(%(id_expertise)s AS integer))
  AND (CAST(%(vinculo)s AS text) IS NULL
       OR (CAST(%(vinculo)s AS text) = 'membro' AND vm.eh_membro)
       OR (CAST(%(vinculo)s AS text) = 'colaborador' AND vc.eh_colaborador))
ORDER BY px.nivel DESC NULLS LAST, pe.nome, pe.id_pessoa, ex.id_expertise
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
