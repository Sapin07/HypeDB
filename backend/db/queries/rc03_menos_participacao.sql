-- RC03 - Os Y que menos participaram ou impactaram, opcionalmente por rede social
-- Objetivo : ranking ascendente dos membros por participação ou por impacto num período, com filtro
--            opcional por rede social (youtube, instagram, linkedin).
-- Parâmetros:
--   de, ate  : (obrigatórios) período, inclusivo.
--   rede     : (opcional) uma rede, sem diferenciar maiúsculas, minúsculas e espaços nas pontas. Com
--              ela, só valem as atividades divulgadas por ao menos um post dessa rede, e só os posts
--              dessa rede contam no impacto.
--   criterio : participacoes ou impacto (padrão no model). É a chave principal do ranking; a outra
--              métrica desempata.
--   limite   : quantas linhas devolver.
-- Tabelas  : membro, atividade, participacao, post_atividade, post, pessoa.
-- Regras   :
--   * Universo: membros cuja permanência cruza o período (entrada até o fim do período e, se já
--     saíram, saída a partir do início). Parte de membro, e não de participacao, para que quem tem
--     zero participações apareça. Ex-membros entram quando pertenceram ao Hype no período.
--   * Participações: atividades distintas que cruzam o período, com participação válida (status
--     diferente de cancelado e desistente).
--   * Impacto: soma do engajamento (curtidas, comentários e compartilhamentos) dos posts DISTINTOS
--     que divulgam essas atividades. Um post que divulga várias atividades da mesma pessoa conta
--     uma vez só para ela.
--   * A posição é um RANK ascendente pelas duas chaves; dentro do empate a ordem é o nome e depois
--     o id. O limite corta linhas, mesmo no meio de um empate.

WITH universo AS (
    -- Membros que pertenciam ao Hype em algum momento do período
    SELECT m.id_pessoa
    FROM membro m
    WHERE m.data_entrada <= CAST(%(ate)s AS date)
      AND (m.data_saida IS NULL OR m.data_saida >= CAST(%(de)s AS date))
),

recorte AS (
    -- Atividades do período e, se pedida uma rede, divulgadas por algum post dela
    SELECT a.id_atividade
    FROM atividade a
    WHERE COALESCE(a.data_fim, a.data_inicio) >= CAST(%(de)s AS date)
      AND a.data_inicio <= CAST(%(ate)s AS date)
      AND (CAST(%(rede)s AS text) IS NULL
           OR EXISTS (SELECT 1
                      FROM post_atividade pa
                      JOIN post p ON p.id_post = pa.id_post
                      WHERE pa.id_atividade = a.id_atividade
                        AND lower(btrim(p.rede)) = lower(btrim(CAST(%(rede)s AS text)))))
),

atividades_do_membro AS (
    -- Atividades distintas em que o membro tem participação válida no recorte
    SELECT DISTINCT p.id_pessoa,
                    p.id_atividade
    FROM participacao p
    JOIN universo u ON u.id_pessoa = p.id_pessoa
    JOIN recorte r  ON r.id_atividade = p.id_atividade
    WHERE p.status NOT IN ('cancelado', 'desistente')
),

posts_do_membro AS (
    -- Posts distintos que divulgam essas atividades (só os da rede, se pedida): um por pessoa
    SELECT DISTINCT am.id_pessoa,
                    p.id_post,
                    p.curtidas + p.comentarios + p.compartilhamentos AS engajamento
    FROM atividades_do_membro am
    JOIN post_atividade pa ON pa.id_atividade = am.id_atividade
    JOIN post p            ON p.id_post = pa.id_post
    WHERE CAST(%(rede)s AS text) IS NULL
       OR lower(btrim(p.rede)) = lower(btrim(CAST(%(rede)s AS text)))
),

totais AS (
    SELECT u.id_pessoa,
           (SELECT COUNT(*)
            FROM atividades_do_membro am
            WHERE am.id_pessoa = u.id_pessoa)                   AS participacoes,
           (SELECT COUNT(*)
            FROM posts_do_membro pm
            WHERE pm.id_pessoa = u.id_pessoa)                   AS posts_distintos,
           (SELECT COALESCE(SUM(pm.engajamento), 0)
            FROM posts_do_membro pm
            WHERE pm.id_pessoa = u.id_pessoa)                   AS impacto
    FROM universo u
),

com_chaves AS (
    SELECT t.id_pessoa,
           pe.nome,
           t.participacoes,
           t.posts_distintos,
           t.impacto,
           CASE WHEN CAST(%(criterio)s AS text) = 'impacto' THEN t.impacto       ELSE t.participacoes END AS chave1,
           CASE WHEN CAST(%(criterio)s AS text) = 'impacto' THEN t.participacoes ELSE t.impacto       END AS chave2
    FROM totais t
    JOIN pessoa pe ON pe.id_pessoa = t.id_pessoa
),

ranking AS (
    SELECT id_pessoa,
           nome,
           participacoes,
           posts_distintos,
           impacto,
           RANK()       OVER (ORDER BY chave1, chave2)                  AS posicao,
           ROW_NUMBER() OVER (ORDER BY chave1, chave2, nome, id_pessoa) AS linha
    FROM com_chaves
)

SELECT posicao,
       id_pessoa,
       nome,
       participacoes,
       posts_distintos,
       impacto
FROM ranking
WHERE linha <= CAST(%(limite)s AS integer)
ORDER BY linha;
