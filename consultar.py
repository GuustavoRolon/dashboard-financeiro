import sqlite3
from pathlib import Path

pasta = Path(__file__).parent
conexao = sqlite3.connect(pasta / "financas.db")

consulta = """
SELECT
    strftime('%Y-%m', t.data) AS mes,
    ROUND(
        SUM(CASE WHEN c.natureza = 'fixa' THEN t.valor ELSE 0 END) * 100.0
        / SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE 0 END),
    1) AS percentual_fixas
FROM transacoes t
JOIN categorias c ON c.id = t.categoria_id
GROUP BY mes
ORDER BY mes
"""

for linha in conexao.execute(consulta):
    print(linha)

conexao.close()