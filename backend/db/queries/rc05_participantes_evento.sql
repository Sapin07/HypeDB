-- RC05 - Participantes de um evento (incluindo externos e colaboradores)
-- Objetivo : listar as participações de um evento, dizendo se a pessoa é membro, colaboradora,
--            as duas coisas ou externa.
-- Parâmetros:
--   id_atividade : (obrigatório) o evento.
--   limit        : quantas linhas devolver (o padrão vem do model de parâmetros).
--   offset       : quantas linhas pular, para paginar.
-- Tabelas  : participacao, evento, pessoa, papel, membro, colaborador.
-- Regras   : devolve uma linha por participação, de todos os status (inscrito, confirmado, concluido,
--            desistente, cancelado); a tela filtra o que quiser. Uma pessoa com dois papéis no
--            evento aparece em duas linhas. A categoria é membro, colaborador, membro_e_colaborador
--            ou externo (nem membro nem colaborador). Se id_atividade não for um evento (ou não
--            existir), a lista é vazia. Ordem: nome, id da pessoa e id do papel.

SELECT pe.id_pessoa,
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
JOIN evento e         ON e.id_atividade = p.id_atividade
JOIN pessoa pe        ON pe.id_pessoa = p.id_pessoa
JOIN papel pa         ON pa.id_papel = p.id_papel
LEFT JOIN membro m    ON m.id_pessoa = pe.id_pessoa
LEFT JOIN colaborador c ON c.id_pessoa = pe.id_pessoa
WHERE p.id_atividade = CAST(%(id_atividade)s AS integer)
ORDER BY pe.nome, pe.id_pessoa, p.id_papel
LIMIT CAST(%(limit)s AS integer) OFFSET CAST(%(offset)s AS integer);
