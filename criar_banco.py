import sqlite3
from pathlib import Path

pasta = Path(__file__).parent
sql = (pasta / "schema.sql").read_text(encoding="utf-8")
conexao = sqlite3.connect(pasta / "financas.db")
conexao.executescript(sql)
conexao.close()

print("Banco criado com sucesso!")