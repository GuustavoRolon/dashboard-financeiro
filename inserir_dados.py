import sqlite3
from pathlib import Path

pasta = Path(__file__).parent
sql = (pasta / "dados.sql").read_text(encoding="utf-8")

conexao = sqlite3.connect(pasta / "financas.db")
conexao.executescript(sql)

consulta =  """
SELECT
    strftime('%Y-%m', t.data) AS mes,
    SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE 0 END) / 100.0 AS receitas,
    SUM(CASE WHEN c.tipo = 'despesa' THEN t.valor ELSE 0 END) / 100.0 AS despesas,
    SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE -t.valor END) / 100.0 AS saldo
FROM transacoes t
JOIN categorias c ON c.id = t.categoria_id
GROUP BY mes
ORDER BY mes
"""

for linha in conexao.execute(consulta):
    print(linha)

conexao.close()