"""Componentes visuais reutilizados pelas páginas."""

import streamlit as st


def exibir_grafico(figura, **layout):
    """Aplica o estilo comum (separadores brasileiros, margens) e exibe o gráfico plotly."""
    figura.update_layout(
        separators=",.",
        margin=dict(l=10, r=10, t=50, b=10),
        legend_title_text="",
        **layout,
    )
    st.plotly_chart(figura, width="stretch")


def exibir_kpis(*kpis):
    """Exibe métricas lado a lado. Cada KPI é (rótulo, valor) ou (rótulo, valor, ajuda)."""
    for coluna, kpi in zip(st.columns(len(kpis)), kpis):
        rotulo, valor, *ajuda = kpi
        coluna.metric(rotulo, valor, help=ajuda[0] if ajuda else None)


def aviso_sem_dados():
    st.info("Nenhum dado encontrado para os filtros selecionados.")
