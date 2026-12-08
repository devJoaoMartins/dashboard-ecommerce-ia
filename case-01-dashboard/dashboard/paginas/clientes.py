"""Página Clientes (Diretora de Customer Success): public_gold_cs.clientes_segmentacao."""

import plotly.express as px
import streamlit as st

from dashboard.banco import carregar_tabela
from dashboard.componentes import aviso_sem_dados, exibir_grafico, exibir_kpis
from dashboard.configuracao import COR_PRIMARIA, CORES_SEGMENTO, ORDEM_SEGMENTOS, TABELA_CLIENTES
from dashboard.formatacao import formatar_inteiro, formatar_moeda

TODOS = "Todos"


def renderizar():
    st.title("Clientes")
    st.caption(f"Fonte: `{TABELA_CLIENTES}`")

    df = carregar_tabela(TABELA_CLIENTES)
    if df.empty:
        aviso_sem_dados()
        return

    vip = df[df["segmento_cliente"] == "VIP"]
    exibir_kpis(
        ("Total Clientes", formatar_inteiro(len(df))),
        ("Clientes VIP", formatar_inteiro(len(vip))),
        ("Receita VIP", formatar_moeda(vip["receita_total"].sum(), casas=0)),
        ("Ticket Médio Geral", formatar_moeda(df["ticket_medio"].mean())),
    )

    # Segmentos conhecidos na ordem padrão; segmentos novos vão ao final.
    existentes = set(df["segmento_cliente"].dropna())
    segmentos = [s for s in ORDEM_SEGMENTOS if s in existentes]
    segmentos += sorted(existentes - set(segmentos))

    esquerda, direita = st.columns(2)
    with esquerda:
        _grafico_distribuicao_segmento(df, segmentos)
    with direita:
        _grafico_receita_segmento(df, segmentos)

    esquerda, direita = st.columns(2)
    with esquerda:
        _grafico_top10(df)
    with direita:
        _grafico_por_estado(df)

    st.subheader("Detalhe dos clientes")
    segmento = st.selectbox("Segmento", [TODOS, *segmentos])
    detalhe = df if segmento == TODOS else df[df["segmento_cliente"] == segmento]
    st.dataframe(detalhe, width="stretch", hide_index=True)


def _grafico_distribuicao_segmento(df, segmentos):
    contagem = df["segmento_cliente"].value_counts().rename_axis("segmento_cliente").reset_index(name="clientes")
    figura = px.pie(
        contagem, names="segmento_cliente", values="clientes", hole=0.4,
        title="Distribuição de Clientes por Segmento",
        color="segmento_cliente", color_discrete_map=CORES_SEGMENTO,
        category_orders={"segmento_cliente": segmentos},
    )
    figura.update_traces(hovertemplate="%{label}<br>%{value:,.0f} clientes (%{percent})<extra></extra>")
    exibir_grafico(figura)


def _grafico_receita_segmento(df, segmentos):
    receita = df.groupby("segmento_cliente", as_index=False)["receita_total"].sum()
    figura = px.bar(
        receita, x="segmento_cliente", y="receita_total", title="Receita por Segmento",
        labels={"segmento_cliente": "Segmento", "receita_total": "Receita (R$)"},
        color="segmento_cliente", color_discrete_map=CORES_SEGMENTO,
        category_orders={"segmento_cliente": segmentos},
    )
    figura.update_traces(hovertemplate="%{x}<br>R$ %{y:,.2f}<extra></extra>")
    exibir_grafico(figura, showlegend=False)


def _grafico_top10(df):
    top10 = df.sort_values("ranking_receita").head(10)
    figura = px.bar(
        top10, x="receita_total", y="nome_cliente", orientation="h", title="Top 10 Clientes",
        labels={"receita_total": "Receita (R$)", "nome_cliente": ""},
        color="segmento_cliente", color_discrete_map=CORES_SEGMENTO,
    )
    # Barras horizontais começam de baixo: inverte para o 1º do ranking ficar no topo.
    figura.update_yaxes(categoryorder="array", categoryarray=top10["nome_cliente"].tolist()[::-1])
    figura.update_traces(hovertemplate="%{y}<br>R$ %{x:,.2f}<extra></extra>")
    exibir_grafico(figura)


def _grafico_por_estado(df):
    estados = df["estado"].value_counts().rename_axis("estado").reset_index(name="clientes")
    figura = px.bar(
        estados, x="estado", y="clientes", title="Clientes por Estado",
        labels={"estado": "Estado", "clientes": "Clientes"},
        color_discrete_sequence=[COR_PRIMARIA],
    )
    figura.update_xaxes(categoryorder="total descending")
    figura.update_traces(hovertemplate="%{x}<br>%{y:,.0f} clientes<extra></extra>")
    exibir_grafico(figura)
