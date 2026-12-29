# Dashboard Financeiro

**Acesse o dashboard:** https://dashboard-financeiro-mxu29hixxjf7ugebwfyour.streamlit.app

Projeto de portfólio que simula o controle financeiro de uma pessoa ao longo de 11 meses (jan a nov de 2026): um extrato "sujo" entra em CSV, é limpo com Python e Pandas, vai para um banco SQLite e é analisado com SQL e um dashboard em Streamlit.

> Todos os dados são **fictícios**, gerados por script, só para estudo.

![Dashboard](prints.png)

## O que o projeto responde

1. Qual foi o saldo de cada mês?
2. Em quais categorias mais se gasta?
3. Quais categorias mais cresceram de um mês para o outro?
4. Quanto da receita vai para despesas fixas?

## Como funciona

```
gerar_dados.py  ->  transacoes_brutas.csv  ->  limpar_dados.py  ->  financas.db  ->  dashboard.py
   (sorteio)           (dados "sujos")        (Pandas + SQLite)       (SQL)         (Streamlit)
```

**Limpeza dos dados (Pandas)**
- Datas em dois formatos (`05/09/2026` e `2026-09-05`) padronizadas para `ano-mês-dia`.
- Textos com espaços e maiúsculas/minúsculas diferentes padronizados.
- Linhas duplicadas removidas.
- Linhas sem valor **rejeitadas e salvas** em `linhas_rejeitadas.csv`, para não sumirem em silêncio.
- Valores convertidos de `380,50` para centavos inteiros (`38050`).

**Banco de dados (SQLite)**
- Duas tabelas ligadas por chave estrangeira: `categorias` e `transacoes`.
- Regras no próprio banco (`CHECK`, `NOT NULL`, `UNIQUE`) para recusar dados inválidos.
- As consultas das quatro perguntas estão em `consultas.sql`.

## Decisões do projeto

- **Valores em centavos:** evita erros de arredondamento nas somas.
- **Linhas sem valor rejeitadas:** prefiro perder um lançamento (registrado em arquivo) a mostrar um número inventado.
- **Fixa ou variável fica em `categorias`:** a informação é definida uma vez por categoria, em vez de repetida em cada lançamento.
- **Investimentos como despesa:** o dinheiro sai da conta, mas é valor guardado, não consumo.

## O que os dados mostram

- O saldo do período foi de R$ 9.216,06 (receitas de R$ 41.127,38 e despesas de R$ 31.911,32).
- Agosto teve o menor saldo (R$ 430,36) e, a partir daí, o saldo cresceu mês a mês, até R$ 1.278,12 em novembro.
- O reajuste do salário em julho (de R$ 3.600 para R$ 3.800) reduziu o peso das despesas fixas.
- O aluguel é a maior despesa (R$ 10.450,00 no período), seguido de mercado e investimentos.

## Tecnologias

Python, SQLite, SQL, Pandas, Plotly e Streamlit.

## Como rodar

Requisitos: Python 3 (desenvolvido com Python 3.14).

```
python -m pip install -r requirements.txt
python -m streamlit run dashboard.py
```

O arquivo `financas.db` já vem pronto no repositório. Para refazer tudo do zero, apague o `financas.db` e rode, nesta ordem, **uma vez cada**:

```
python gerar_dados.py
python criar_banco.py
python inserir_dados.py
python limpar_dados.py
```

## Estrutura

| Arquivo | Para que serve |
|---|---|
| `gerar_dados.py` | Gera o CSV fictício e "sujo" |
| `schema.sql` | Estrutura das tabelas |
| `dados.sql` | Categorias iniciais |
| `criar_banco.py` | Cria o banco a partir do `schema.sql` |
| `inserir_dados.py` | Cadastra as categorias |
| `limpar_dados.py` | Limpa o CSV e grava as transações |
| `consultas.sql` | Consultas das quatro perguntas |
| `dashboard.py` | Dashboard em Streamlit |
| `consultar.py` | Roda a consulta de despesas fixas direto no banco | 