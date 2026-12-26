import pandas as pd
from pathlib import Path

pasta = Path(__file__).parent
df = pd.read_csv(pasta / "transacoes_brutas.csv", sep=";")

iso = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
br = pd.to_datetime(df["data"], format="%d/%m/%Y", errors="coerce")
df["data"] = iso.fillna(br).dt.strftime("%Y-%m-%d")

df["descricao"] = df["descricao"].str.strip()
df["categoria"] = df["categoria"].str.strip().str.capitalize()


df = df.drop_duplicates()

sem_valor = df[df["valor"].isna()]

if not sem_valor.empty:
    sem_valor.to_csv(pasta / "linhas_rejeitadas.csv", sep=";", index=False)
    print(f"{len(sem_valor)} linha(s) sem valor foram rejeitadas.")

df = df.dropna(subset=["valor"])

df["valor"] = df["valor"].str.replace(",", ".").astype(float)
df["valor"] = (df["valor"] * 100).round().astype(int)

import sqlite3

conexao = sqlite3.connect(pasta / "financas.db")
categorias = pd.read_sql_query("SELECT id, nome FROM categorias", conexao)
conexao.close()

df = df.merge(categorias, left_on="categoria", right_on="nome", how="left")

df = df.rename(columns={"id": "categoria_id"})
df = df[["data", "descricao", "valor", "categoria_id"]]

conexao = sqlite3.connect(pasta / "financas.db")
df.to_sql("transacoes", conexao, if_exists="append", index=False)
conexao.close()

print(f"{len(df)} transações gravadas no banco.")