"""Página Vendas (Diretor Comercial): public_gold_sales.vendas_temporais."""

import plotly.express as px
import streamlit as st

from dashboard.banco import carregar_tabela
from dashboard.componentes import aviso_sem_dados, exibir_grafico, exibir_kpis
from dashboard.configuracao import COR_PRIMARIA, TABELA_VENDAS
from dashboard.formatacao import formatar_inteiro, formatar_moeda, indice_dia_semana, nome_mes

TODOS = "Todos"


def renderizar():
    st.title("Vendas")
    st.caption(f"Fonte: `{TABELA_VENDAS}`")

    df = carregar_tabela(TABELA_VENDAS)

    meses = sorted(df["mes_venda"].dropna().unique().tolist())
    mes = st.selectbox("Mês", [TODOS, *meses], format_func=lambda m: m if m == TODOS else nome_mes(m))
    if mes != TODOS:
        df = df[df["mes_venda"] == mes]

    if df.empty:
        aviso_sem_dados()
        return

    receita = df["receita_total"].sum()
    vendas = df["total_vendas"].sum()
    # A tabela tem uma linha por dia e hora: somar todas contaria o mesmo cliente
    # várias vezes no dia. Usa o maior valor de cada dia e soma entre os dias.
    clientes = df.groupby("data_venda")["total_clientes_unicos"].max().sum()

    exibir_kpis(
        ("Receita Total", formatar_moeda(receita)),
        ("Total de Vendas", formatar_inteiro(vendas)),
        ("Ticket Médio", formatar_moeda(receita / vendas if vendas else None)),
        ("Clientes Únicos", formatar_inteiro(clientes),
         "Maior número de clientes únicos de cada dia, somado entre os dias do período."),
    )

    _grafico_receita_diaria(df)
    esquerda, direita = st.columns(2)
    with esquerda:
        _grafico_receita_dia_semana(df)
    with direita:
        _grafico_vendas_por_hora(df)


def _grafico_receita_diaria(df):
    diario = df.groupby("data_venda", as_index=False)["receita_total"].sum().sort_values("data_venda")
    figura = px.line(
        diario, x="data_venda", y="receita_total", title="Receita Diária", markers=True,
        labels={"data_venda": "Data", "receita_total": "Receita (R$)"},
        color_discrete_sequence=[COR_PRIMARIA],
    )
    figura.update_traces(hovertemplate="%{x|%d/%m/%Y}<br>R$ %{y:,.2f}<extra></extra>")
    exibir_grafico(figura)


def _grafico_receita_dia_semana(df):
    por_dia = df.groupby("dia_semana_nome", as_index=False)["receita_total"].sum()
    ordem = sorted(por_dia["dia_semana_nome"].tolist(), key=indice_dia_semana)
    figura = px.bar(
        por_dia, x="dia_semana_nome", y="receita_total", title="Receita por Dia da Semana",
        labels={"dia_semana_nome": "Dia da semana", "receita_total": "Receita (R$)"},
        category_orders={"dia_semana_nome": ordem},
        color_discrete_sequence=[COR_PRIMARIA],
    )
    figura.update_traces(hovertemplate="%{x}<br>R$ %{y:,.2f}<extra></extra>")
    exibir_grafico(figura)


def _grafico_vendas_por_hora(df):
    por_hora = (
        df.groupby("hora_venda")["total_vendas"].sum()
        .reindex(range(24), fill_value=0)
        .rename_axis("hora_venda").reset_index()
    )
    figura = px.bar(
        por_hora, x="hora_venda", y="total_vendas", title="Volume de Vendas por Hora",
        labels={"hora_venda": "Hora", "total_vendas": "Vendas"},
        color_discrete_sequence=[COR_PRIMARIA],
    )
    figura.update_xaxes(tickmode="linear", dtick=1)
    figura.update_traces(hovertemplate="%{x}h<br>%{y:,.0f} vendas<extra></extra>")
    exibir_grafico(figura)
