-- origem: app/services/tarefas.py :: TarefaService.progresso_projetos
SELECT a.id_atividade,
       a.nome,
       a.status,
       a.data_inicio,
       a.data_fim,
       -- papel "Supervisor" é quem orienta o projeto
       (SELECT string_agg(pe.nome, ', ' ORDER BY pe.nome)
        FROM participacao p
        JOIN papel pa  ON pa.id_papel = p.id_papel
        JOIN pessoa pe ON pe.id_pessoa = p.id_pessoa
        WHERE p.id_atividade = a.id_atividade
          AND pa.nome = 'Supervisor'
          AND p.status NOT IN ('cancelado', 'desistente'))                   AS supervisor,
       (SELECT COUNT(DISTINCT p.id_pessoa)
        FROM participacao p
        WHERE p.id_atividade = a.id_atividade
          AND p.status NOT IN ('cancelado', 'desistente'))                   AS equipe,
       COUNT(t.id_tarefa)                                                    AS tarefas,
       COUNT(t.id_tarefa) FILTER (WHERE t.status = 'concluida')              AS concluidas,
       COUNT(t.id_tarefa) FILTER (WHERE t.status <> 'concluida'
                                    AND t.prazo < CURRENT_DATE)              AS atrasadas,
       CAST(ROUND(100.0 * COUNT(t.id_tarefa) FILTER (WHERE t.status = 'concluida')
                  / NULLIF(COUNT(t.id_tarefa), 0), 1) AS double precision)   AS pct_concluido
FROM atividade a
LEFT JOIN tarefa t ON t.id_atividade = a.id_atividade
WHERE a.subtipo = 'PROJETO'
  AND (CAST(%(status)s AS status_atividade[]) IS NULL
       OR a.status = ANY(CAST(%(status)s AS status_atividade[])))
GROUP BY a.id_atividade
ORDER BY a.data_inicio DESC, a.nome;
