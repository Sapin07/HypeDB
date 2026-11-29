-- origem: app/services/parceiros.py :: LancamentoService.saldo
SELECT coalesce(sum(valor) FILTER (WHERE tipo = 'receita'), 0) AS receitas,
       coalesce(sum(valor) FILTER (WHERE tipo = 'despesa'), 0) AS despesas,
       coalesce(sum(CASE tipo WHEN 'receita' THEN valor ELSE -valor END), 0) AS saldo
FROM lancamento
-- WHERE data >= %s AND data <= %s
