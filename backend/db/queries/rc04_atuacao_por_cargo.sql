-- RC04 - Pessoas por cargo ocupado: quem mais e quem menos atuou em cada cargo de cada setor
-- Objetivo : para cada par setor e cargo, os membros que mais (ou menos) tempo ocuparam o cargo.
-- Parâmetros (todos opcionais; NULL = sem filtro), exceto ordem e limite, que têm padrão no model:
--   de, ate  : período. Cada período de ocupa é recortado por ele. Sem de não há limite inferior.
--              Sem ate, o cargo ainda aberto (data_fim nula) conta até a data de hoje.
--   id_setor : um setor.
--   id_cargo : um cargo.
--   ordem    : mais (maior tempo primeiro) ou menos (menor tempo primeiro).
--   limite   : quantas pessoas devolver por setor e cargo.
-- Tabelas  : ocupa, setor, cargo, pessoa.
-- Regras   : dias_no_cargo soma os dias (contando o primeiro e o último) de todos os períodos da
--            pessoa naquele setor e cargo dentro do recorte. Quem não ocupava o cargo no período
--            não aparece. A posição é um RANK dentro do setor e cargo; dentro do empate a ordem é o
--            nome e depois o id. O limite corta linhas, mesmo no meio de um empate.

WITH limites AS (
    SELECT CAST(%(de)s AS date)                          AS de,
           COALESCE(CAST(%(ate)s AS date), CURRENT_DATE) AS ate
),

trechos AS (
    -- Cada período do ocupa, recortado pelo período pedido
    SELECT o.id_membro,
           o.id_setor,
           o.id_cargo,
           GREATEST(o.data_inicio, COALESCE(l.de, o.data_inicio)) AS inicio,
           LEAST(COALESCE(o.data_fim, l.ate), l.ate)              AS fim
    FROM ocupa o
    CROSS JOIN limites l
    WHERE (CAST(%(id_setor)s AS integer) IS NULL
           OR o.id_setor = CAST(%(id_setor)s AS integer))
      AND (CAST(%(id_cargo)s AS integer) IS NULL
           OR o.id_cargo = CAST(%(id_cargo)s AS integer))
),

dias AS (
    SELECT id_setor,
           id_cargo,
           id_membro,
           SUM(fim - inicio + 1) AS dias_no_cargo
    FROM trechos
    WHERE fim >= inicio
    GROUP BY id_setor, id_cargo, id_membro
),

com_chave AS (
    -- chave maior significa "mais à frente" no sentido pedido
    SELECT d.id_setor,
           s.nome AS setor,
           d.id_cargo,
           c.nome AS cargo,
           d.id_membro AS id_pessoa,
           pe.nome,
           d.dias_no_cargo,
           CASE WHEN CAST(%(ordem)s AS text) = 'menos'
                THEN -d.dias_no_cargo
                ELSE d.dias_no_cargo
           END AS chave
    FROM dias d
    JOIN setor s   ON s.id_setor = d.id_setor
    JOIN cargo c   ON c.id_cargo = d.id_cargo
    JOIN pessoa pe ON pe.id_pessoa = d.id_membro
),

ranking AS (
    SELECT id_setor,
           setor,
           id_cargo,
           cargo,
           id_pessoa,
           nome,
           dias_no_cargo,
           RANK()       OVER (PARTITION BY id_setor, id_cargo ORDER BY chave DESC)                  AS posicao,
           ROW_NUMBER() OVER (PARTITION BY id_setor, id_cargo ORDER BY chave DESC, nome, id_pessoa) AS linha
    FROM com_chave
)

SELECT id_setor,
       setor,
       id_cargo,
       cargo,
       posicao,
       id_pessoa,
       nome,
       dias_no_cargo
FROM ranking
WHERE linha <= CAST(%(limite)s AS integer)
ORDER BY id_setor, id_cargo, linha;
