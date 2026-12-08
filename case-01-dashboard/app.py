"""Ponto de entrada do dashboard E-commerce Analytics.

Execute com: streamlit run app.py
"""

from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from dashboard.configuracao import CACHE_TTL_SEGUNDOS, TITULO_APP
from dashboard.paginas import PAGINAS

st.set_page_config(page_title=TITULO_APP, page_icon="📊", layout="wide")
load_dotenv(Path(__file__).parent / ".env")


def main():
    st.sidebar.title(TITULO_APP)
    pagina = st.sidebar.radio("Navegação", list(PAGINAS))
    st.sidebar.divider()
    if st.sidebar.button("🔄 Atualizar dados", width="stretch"):
        st.cache_data.clear()
    st.sidebar.caption(f"Os dados ficam em cache por até {CACHE_TTL_SEGUNDOS} segundos.")
    PAGINAS[pagina]()


main()
