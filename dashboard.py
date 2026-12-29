import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Financeiro", layout="wide")

PALETA = ["#2563EB", "#F59E0B", "#DC2626", "#16A34A", "#7C3AED", "#0891B2"]

CORES_CATEGORIAS = {
    "Aluguel": "#2563EB",
    "Mercado": "#F59E0B",
    "Investimentos": "#0891B2",
    "Educação": "#DB2777",
    "Lazer": "#7C3AED",
    "Internet": "#64748B",
    "Assinaturas": "#EA580C",
    "Transporte": "#92400E",
    "Restaurantes": "#4F46E5",
    "Saúde": "#0369A1",
}

pasta = Path(__file__).parent

def brl(valor):
    texto = f"{abs(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-R$ " if valor < 0 else "R$ ") + texto


def carregar(consulta, params=None):
    conexao = sqlite3.connect(pasta / "financas.db")
    tabela = pd.read_sql_query(consulta, conexao, params=params)
    conexao.close()
    return tabela

def rosca(periodo, receita_total, despesa_total, altura=300):
    destino = carregar("""
    SELECT
        CASE
            WHEN c.nome = 'Investimentos' THEN 'Investimentos'
            WHEN c.natureza = 'fixa' THEN 'Despesas fixas'
            ELSE 'Despesas variáveis'
        END AS grupo,
        SUM(t.valor) / 100.0 AS total
    FROM transacoes t
    JOIN categorias c ON c.id = t.categoria_id
    WHERE c.tipo = 'despesa'
      AND (:periodo = 'Todos' OR strftime('%Y-%m', t.data) = :periodo)
    GROUP BY grupo
    """, params={"periodo": periodo})
    sobra = pd.DataFrame(
        [{"grupo": "Sobra", "total": max(receita_total - despesa_total, 0)}]
    )
    destino = pd.concat([destino, sobra], ignore_index=True)

    figura = px.pie(
        destino, names="grupo", values="total", hole=0.6, color="grupo",
        color_discrete_map={
            "Despesas fixas": "#2563EB",
            "Despesas variáveis": "#F59E0B",
            "Investimentos": "#0891B2",
            "Sobra": "#16A34A",
        },
    )
    figura.update_traces(textinfo="percent", textfont_size=14, insidetextorientation="horizontal")
    figura.update_layout(
        height=altura, margin=dict(t=10, b=10, l=10, r=10),
        legend=dict(orientation="h", yanchor="top", y=-0.02, xanchor="center", x=0.5),
        annotations=[dict(
            text=f"<b>{brl(receita_total)}</b><br>receita",
            x=0.5, y=0.5, showarrow=False, font_size=14,
        )],
    )
    return figura


saldo = carregar("""
SELECT
    strftime('%Y-%m', t.data) AS mes,
    SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE 0 END) / 100.0 AS receitas,
    SUM(CASE WHEN c.tipo = 'despesa' THEN t.valor ELSE 0 END) / 100.0 AS despesas,
    SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE -t.valor END) / 100.0 AS saldo,
    SUM(CASE WHEN c.natureza = 'fixa' THEN t.valor ELSE 0 END) / 100.0 AS despesas_fixas
FROM transacoes t
JOIN categorias c ON c.id = t.categoria_id
GROUP BY mes
ORDER BY mes
""")

gastos = carregar("""
SELECT c.nome, SUM(t.valor) / 100.0 AS total
FROM transacoes t
JOIN categorias c ON c.id = t.categoria_id
WHERE c.tipo = 'despesa'
GROUP BY c.nome
ORDER BY total DESC
""")

fixas = carregar("""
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
""")

st.title("Dashboard Financeiro")
st.caption("Dados fictícios, criados para fins de estudo.")

aba0, aba1, aba2, aba3 = st.tabs(["Resumo", "Visão geral", "Categorias", "Comparação"])

with aba0:
    col_titulo, col_filtro = st.columns([3, 1])
    col_titulo.subheader("Resumo do período")
    periodo = col_filtro.selectbox("Período", ["Todos"] + saldo["mes"].tolist())

    if periodo == "Todos":
        selecionado = saldo
    else:
        selecionado = saldo[saldo["mes"] == periodo]

    receitas = selecionado["receitas"].sum()
    despesas = selecionado["despesas"].sum()
    resultado = receitas - despesas
    pct_fixas = selecionado["despesas_fixas"].sum() * 100 / receitas if receitas else 0

    delta_rec = delta_desp = delta_saldo = None
    if periodo != "Todos":
        posicao = saldo.index[saldo["mes"] == periodo][0]
        if posicao > 0:
            mes_anterior_linha = saldo.iloc[posicao - 1]
            delta_rec = brl(receitas - mes_anterior_linha["receitas"])
            delta_desp = brl(despesas - mes_anterior_linha["despesas"])
            delta_saldo = brl(resultado - mes_anterior_linha["saldo"])

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Receitas", brl(receitas), delta=delta_rec)
    m2.metric("Despesas", brl(despesas), delta=delta_desp, delta_color="inverse")
    m3.metric("Saldo", brl(resultado), delta=delta_saldo)
    m4.metric("Despesas fixas", f"{pct_fixas:.1f}%".replace(".", ",") + " da receita")
    g1, g2, g3 = st.columns([2, 1.6, 1.4])

    with g1:
        st.markdown("**Receitas e despesas por mês**")
        fig_barras = px.bar(
            selecionado, x="mes", y=["receitas", "despesas"], barmode="group",
            color_discrete_map={"receitas": "#16A34A", "despesas": "#DC2626"},
            labels={"mes": "", "value": "R$", "variable": ""},
        )
        fig_barras.update_layout(height=300, margin=dict(t=10, b=10))
        fig_barras.update_xaxes(type="category")
        st.plotly_chart(fig_barras)

    with g2:
        st.markdown("**Gastos por categoria**")
        gastos_periodo = carregar("""
        SELECT c.nome, SUM(t.valor) / 100.0 AS total
        FROM transacoes t
        JOIN categorias c ON c.id = t.categoria_id
        WHERE c.tipo = 'despesa'
          AND (:periodo = 'Todos' OR strftime('%Y-%m', t.data) = :periodo)
        GROUP BY c.nome
        ORDER BY total DESC
        """, params={"periodo": periodo})
        fig_cat = px.bar(
            gastos_periodo, x="total", y="nome", orientation="h",
            color="nome", color_discrete_map=CORES_CATEGORIAS,
            labels={"total": "R$", "nome": ""},
        )
        fig_cat.update_layout(
            showlegend=False, height=300, margin=dict(t=10, b=10),
            yaxis={"categoryorder": "total ascending"},
        )
        st.plotly_chart(fig_cat)

        with g3:
         st.markdown("**Para onde vai a receita**")
         st.plotly_chart(rosca(periodo, receitas, despesas))

    st.info(
    "**O que os dados mostram**\n\n"
    "- A receita mensal subiu de R$ 3.600,00 para R$ 3.800,00 em julho, além de um extra de R$ 527,38 nesse mês.\n"
    "- As despesas fixas representaram entre 30,5% e 36,7% da receita mensal, fechando o ano com 35,3% da receita.\n"
    "- Agosto teve o menor saldo (R$ 430,36). A partir daí, o saldo cresceu mês a mês, chegando a R$ 1.278,12 em novembro.\n"
    "- O aluguel foi a maior despesa do ano (R$ 10.450,00), seguido de mercado (R$ 5.948,12) e investimentos (R$ 4.700,00, valor guardado, não consumo).\n"
)

with aba1:
    esquerda, direita = st.columns(2)

    with esquerda:
        st.subheader("Receitas e despesas por mês")
        grafico = px.bar(
            saldo, x="mes", y=["receitas", "despesas"], barmode="group",
            color_discrete_map={"receitas": "#16A34A", "despesas": "#DC2626"},
            labels={"mes": "Mês", "value": "R$", "variable": ""},
        )
        grafico.update_xaxes(type="category")
        st.plotly_chart(grafico)

    with direita:
        st.subheader("Despesas fixas (% da receita)")
        grafico_fixas = px.line(
            fixas, x="mes", y="percentual_fixas", markers=True,
            labels={"mes": "Mês", "percentual_fixas": "% da receita"},
        )
        grafico_fixas.update_traces(line_color="#2563EB")
        grafico_fixas.update_xaxes(type="category")
        st.plotly_chart(grafico_fixas)

    with st.expander("Ver tabela"):
        st.dataframe(saldo)

with aba2:
    esq, dir = st.columns(2)

    with esq:
        st.subheader("Gastos por categoria")
        grafico_gastos = px.bar(
            gastos, x="total", y="nome", orientation="h",
            color="nome", color_discrete_map=CORES_CATEGORIAS,
            labels={"total": "R$", "nome": ""},
        )
        grafico_gastos.update_layout(
            showlegend=False, height=450,
            yaxis={"categoryorder": "total ascending"},
        )
        st.plotly_chart(grafico_gastos)

    with dir:
        st.subheader("Para onde vai a receita")
        st.plotly_chart(rosca("Todos", saldo["receitas"].sum(), saldo["despesas"].sum(), altura=450))

with aba3:
    st.subheader("Variação dos gastos entre dois meses")

    meses = saldo["mes"].tolist()
    coluna_a, coluna_b = st.columns(2)
    mes_anterior = coluna_a.selectbox("Mês de comparação", meses, index=len(meses) - 2)
    mes_atual = coluna_b.selectbox("Mês atual", meses, index=len(meses) - 1)

    variacao = carregar("""
    SELECT
        c.nome,
        SUM(CASE WHEN strftime('%Y-%m', t.data) = :anterior THEN t.valor ELSE 0 END) / 100.0 AS anterior,
        SUM(CASE WHEN strftime('%Y-%m', t.data) = :atual THEN t.valor ELSE 0 END) / 100.0 AS atual,
        (SUM(CASE WHEN strftime('%Y-%m', t.data) = :atual THEN t.valor ELSE 0 END)
         - SUM(CASE WHEN strftime('%Y-%m', t.data) = :anterior THEN t.valor ELSE 0 END)) / 100.0 AS diferenca
    FROM transacoes t
    JOIN categorias c ON c.id = t.categoria_id
    WHERE c.tipo = 'despesa'
    GROUP BY c.nome
    ORDER BY diferenca DESC
    """, params={"anterior": mes_anterior, "atual": mes_atual})

    variacao["situacao"] = variacao["diferenca"].apply(
        lambda v: "Aumentou" if v > 0 else ("Diminuiu" if v < 0 else "Igual")
    )
    grafico_variacao = px.bar(
        variacao, x="nome", y="diferenca", color="situacao",
        color_discrete_map={"Aumentou": "#DC2626", "Diminuiu": "#16A34A", "Igual": "#9CA3AF"},
        labels={"nome": "", "diferenca": "Diferença (R$)", "situacao": ""},
    )
    st.plotly_chart(grafico_variacao)

    st.caption(
        "Linhas sem valor são rejeitadas na limpeza dos dados e podem afetar comparações "
        "entre meses."
    )
    with st.expander("Ver tabela"):
        st.dataframe(variacao)