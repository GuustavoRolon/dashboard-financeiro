import csv
import random
from datetime import date
from pathlib import Path

random.seed(42)

pasta = Path(__file__).parent
ANO = 2026
MESES = range(1, 12) 
VARIAVEIS = {"Mercado", "Transporte", "Lazer", "Restaurantes", "Saúde"}

linhas = []


def adicionar(mes, dia, descricao, valor, categoria):
    linhas.append({
        "data": date(ANO, mes, dia),
        "descricao": descricao,
        "valor": round(valor, 2),
        "categoria": categoria,
    })


for mes in MESES:
 
    salario = 3600.00 if mes < 7 else 3800.00
    adicionar(mes, 5, "Salário", salario, "Salário")
    if random.random() < 0.3:
        adicionar(mes, 20, "Trabalho extra", random.uniform(300, 900), "Extras")

    adicionar(mes, 10, "Aluguel", 950.00, "Aluguel")
    adicionar(mes, 12, "Internet", 119.90, "Internet")
    adicionar(mes, 15, "Streaming", 39.90, "Assinaturas")
    adicionar(mes, 15, "Música", 21.90, "Assinaturas")
    adicionar(mes, 8, "Curso online", 189.90, "Educação")
    adicionar(mes, 25, "Aporte mensal", random.choice([300, 400, 500, 600]), "Investimentos")

    for _ in range(random.randint(3, 4)):
        adicionar(mes, random.randint(1, 28), "Compra no mercado", random.uniform(80, 220), "Mercado")
    for _ in range(random.randint(4, 7)):
        adicionar(mes, random.randint(1, 28),
                  random.choice(["Combustível", "Aplicativo de transporte", "Transporte público"]),
                  random.uniform(12, 70), "Transporte")
    for _ in range(random.randint(1, 2)):
        adicionar(mes, random.randint(1, 28),
                  random.choice(["Cinema", "Show", "Parque", "Jogo"]),
                  random.uniform(30, 150), "Lazer")
    for _ in range(random.randint(2, 4)):
        adicionar(mes, random.randint(1, 28),
                  random.choice(["Almoço fora", "Jantar", "Lanchonete"]),
                  random.uniform(35, 110), "Restaurantes")
    if random.random() < 0.4:
        adicionar(mes, random.randint(1, 28),
                  random.choice(["Farmácia", "Consulta"]),
                  random.uniform(60, 250), "Saúde")

linhas.sort(key=lambda linha: linha["data"])

candidatas = [i for i, linha in enumerate(linhas) if linha["categoria"] in VARIAVEIS]
sem_valor = set(random.sample(candidatas, 2))

def formatar_data(d):
    if random.random() < 0.5:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%Y-%m-%d")

def sujar_categoria(nome):
    sorteio = random.random()
    if sorteio < 0.15:
        return nome.lower()
    if sorteio < 0.25:
        return nome.upper()
    if sorteio < 0.35:
        return f" {nome} "
    return nome

def sujar_descricao(texto):
    if random.random() < 0.1:
        return f"  {texto}  "
    return texto


saida = []
for i, linha in enumerate(linhas):
    saida.append({
        "data": formatar_data(linha["data"]),
        "descricao": sujar_descricao(linha["descricao"]),
        "valor": "" if i in sem_valor else f"{linha['valor']:.2f}".replace(".", ","),
        "categoria": sujar_categoria(linha["categoria"]),
    })

for linha in random.sample(saida, 2):
    saida.append(dict(linha))

with open(pasta / "transacoes_brutas.csv", "w", newline="", encoding="utf-8") as arquivo:
    escritor = csv.DictWriter(
        arquivo, fieldnames=["data", "descricao", "valor", "categoria"], delimiter=";"
    )
    escritor.writeheader()
    escritor.writerows(saida)

print(f"{len(saida)} linhas geradas em transacoes_brutas.csv")