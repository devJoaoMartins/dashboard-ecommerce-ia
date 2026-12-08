"""Página Pricing (Diretor de Pricing): public_gold_pricing.precos_competitividade."""

import plotly.express as px
import streamlit as st

from dashboard.banco import carregar_tabela
from dashboard.componentes import aviso_sem_dados, exibir_grafico, exibir_kpis
from dashboard.configuracao import (
    COR_NEGATIVA, COR_NEUTRA, COR_POSITIVA, CORES_CLASSIFICACAO_PRECO, TABELA_PRICING,
)
from dashboard.formatacao import formatar_inteiro, formatar_moeda, formatar_percentual

DIFERENCA = "diferenca_percentual_vs_media"
MAIS_CARO = "MAIS_CARO_QUE_TODOS"
MAIS_BARATO = "MAIS_BARATO_QUE_TODOS"


def renderizar():
    st.title("Pricing")
    st.caption(f"Fonte: `{TABELA_PRICING}`")

    df = carregar_tabela(TABELA_PRICING)

    # O PRD cita `classificacao_preco` e `classificacao`; usa a que existir na tabela.
    classificacao = "classificacao_preco" if "classificacao_preco" in df.columns else "classificacao"

    categorias = sorted(df["categoria"].dropna().unique().tolist())
    selecionadas = st.multiselect("Categorias", categorias, placeholder="Todas as categorias")
    if selecionadas:
        df = df[df["categoria"].isin(selecionadas)]

    if df.empty:
        aviso_sem_dados()
        return

    exibir_kpis(
        ("Total Produtos Monitorados", formatar_inteiro(len(df))),
        ("Mais Caros que Todos", formatar_inteiro((df[classificacao] == MAIS_CARO).sum())),
        ("Mais Baratos que Todos", formatar_inteiro((df[classificacao] == MAIS_BARATO).sum())),
        ("Diferença Média vs Mercado", formatar_percentual(df[DIFERENCA].mean())),
    )

    esquerda, direita = st.columns(2)
    with esquerda:
        _grafico_classificacao(df, classificacao)
    with direita:
        _grafico_competitividade_categoria(df)

    _grafico_competitividade_volume(df, classificacao)
    _tabela_alertas(df, classificacao)


def _grafico_classificacao(df, classificacao):
    contagem = df[classificacao].value_counts().rename_axis(classificacao).reset_index(name="produtos")
    figura = px.pie(
        contagem, names=classificacao, values="produtos", title="Posicionamento de Preço vs Concorrência",
        color=classificacao, color_discrete_map=CORES_CLASSIFICACAO_PRECO,
    )
    figura.update_traces(hovertemplate="%{label}<br>%{value:,.0f} produtos (%{percent})<extra></extra>")
    exibir_grafico(figura)


def _grafico_competitividade_categoria(df):
    por_categoria = df.groupby("categoria", as_index=False)[DIFERENCA].mean().sort_values(DIFERENCA)
    por_categoria["posicao"] = por_categoria[DIFERENCA].apply(
        lambda v: "Mais barato" if v < 0 else ("Mais caro" if v > 0 else "Na média")
    )
    figura = px.bar(
        por_categoria, x="categoria", y=DIFERENCA, title="Competitividade por Categoria",
        labels={"categoria": "Categoria", DIFERENCA: "Diferença média vs mercado (%)"},
        color="posicao",
        color_discrete_map={"Mais barato": COR_POSITIVA, "Mais caro": COR_NEGATIVA, "Na média": COR_NEUTRA},
    )
    figura.update_traces(hovertemplate="%{x}<br>%{y:+,.1f}%<extra></extra>")
    figura.add_hline(y=0, line_width=1, line_color=COR_NEUTRA)
    exibir_grafico(figura)


def _grafico_competitividade_volume(df, classificacao):
    dispersao = df.copy()
    # O tamanho da bolha não aceita valores negativos ou nulos.
    dispersao["tamanho"] = dispersao["receita_total"].fillna(0).clip(lower=0)
    figura = px.scatter(
        dispersao, x=DIFERENCA, y="quantidade_total", color=classificacao, size="tamanho",
        title="Competitividade x Volume de Vendas",
        labels={DIFERENCA: "Diferença vs média do mercado (%)", "quantidade_total": "Quantidade vendida"},
        color_discrete_map=CORES_CLASSIFICACAO_PRECO,
        hover_name="nome_produto" if "nome_produto" in dispersao.columns else None,
        hover_data={"tamanho": False, "receita_total": ":,.2f"},
    )
    figura.add_vline(x=0, line_width=1, line_dash="dash", line_color=COR_NEUTRA)
    exibir_grafico(figura)


def _tabela_alertas(df, classificacao):
    st.subheader("Produtos em Alerta (mais caros que todos os concorrentes)")
    colunas = ["produto_id", "nome_produto", "categoria", "nosso_preco", "preco_maximo_concorrentes", DIFERENCA]
    alertas = df[df[classificacao] == MAIS_CARO][colunas].sort_values(DIFERENCA, ascending=False)
    if alertas.empty:
        st.success("Nenhum produto está mais caro que todos os concorrentes.")
        return

    exibicao = alertas.copy()
    exibicao["nosso_preco"] = exibicao["nosso_preco"].map(formatar_moeda)
    exibicao["preco_maximo_concorrentes"] = exibicao["preco_maximo_concorrentes"].map(formatar_moeda)
    exibicao[DIFERENCA] = exibicao[DIFERENCA].map(formatar_percentual)
    st.dataframe(
        exibicao, width="stretch", hide_index=True,
        column_config={
            "produto_id": "ID",
            "nome_produto": "Produto",
            "categoria": "Categoria",
            "nosso_preco": "Nosso preço",
            "preco_maximo_concorrentes": "Maior preço concorrente",
            DIFERENCA: "Diferença vs média",
        },
    )
