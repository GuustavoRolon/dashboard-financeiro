-- Pergunta 1: saldo por mês
SELECT
    strftime('%Y-%m', t.data) AS mes,
    SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE 0 END) / 100.0 AS receitas,
    SUM(CASE WHEN c.tipo = 'despesa' THEN t.valor ELSE 0 END) / 100.0 AS despesas,
    SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE -t.valor END) / 100.0 AS saldo
FROM transacoes t
JOIN categorias c ON c.id = t.categoria_id
GROUP BY mes
ORDER BY mes;

-- Pergunta 2: gastos por categoria
SELECT c.nome, SUM(t.valor) / 100.0 AS total
FROM transacoes t
JOIN categorias c ON c.id = t.categoria_id
WHERE c.tipo = 'despesa'
GROUP BY c.nome
ORDER BY total DESC;

-- Pergunta 3: variação dos gastos entre outubro e novembro
SELECT
    c.nome,
    SUM(CASE WHEN strftime('%Y-%m', t.data) = '2026-10' THEN t.valor ELSE 0 END) / 100.0 AS outubro,
    SUM(CASE WHEN strftime('%Y-%m', t.data) = '2026-11' THEN t.valor ELSE 0 END) / 100.0 AS novembro,
    SUM(CASE WHEN strftime('%Y-%m', t.data) = '2026-11' THEN t.valor
             WHEN strftime('%Y-%m', t.data) = '2026-10' THEN -t.valor
             ELSE 0 END) / 100.0 AS diferenca
FROM transacoes t
JOIN categorias c ON c.id = t.categoria_id
WHERE c.tipo = 'despesa'
GROUP BY c.nome
ORDER BY diferenca DESC;

-- Pergunta 4: percentual da receita em despesas fixas
SELECT
    strftime('%Y-%m', t.data) AS mes,
    ROUND(
        SUM(CASE WHEN c.natureza = 'fixa' THEN t.valor ELSE 0 END) * 100.0
        / SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE 0 END),
    1) AS percentual_fixas
FROM transacoes t
JOIN categorias c ON c.id = t.categoria_id
GROUP BY mes
ORDER BY mes;