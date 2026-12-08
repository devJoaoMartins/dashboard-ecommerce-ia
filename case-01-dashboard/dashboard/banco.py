"""Acesso ao PostgreSQL (Supabase): conexão, consulta e tratamento de erros."""

import os
from decimal import Decimal

import pandas as pd
import psycopg2
import streamlit as st

from dashboard.configuracao import CACHE_TTL_SEGUNDOS, VARIAVEIS_BANCO


class ErroBanco(Exception):
    """Erro de conexão/consulta com mensagem amigável para o usuário."""

    def __init__(self, mensagem: str, detalhe: str = ""):
        super().__init__(mensagem)
        self.detalhe = detalhe


def _parametros_conexao() -> dict:
    """Usa DATABASE_URL (connection string do Supabase) ou, na falta dela, as variáveis SUPABASE_*."""
    url = os.getenv("DATABASE_URL")
    if url:
        return {"dsn": url}

    ausentes = [nome for nome in VARIAVEIS_BANCO if not os.getenv(nome)]
    if ausentes:
        raise ErroBanco(
            "Configuração do banco incompleta. Preencha o arquivo `.env` (veja `.env.example`).",
            "Defina DATABASE_URL ou as variáveis ausentes: " + ", ".join(ausentes),
        )
    return {
        "host": os.getenv("SUPABASE_HOST"),
        "port": os.getenv("SUPABASE_PORT"),
        "dbname": os.getenv("SUPABASE_DB"),
        "user": os.getenv("SUPABASE_USER"),
        "password": os.getenv("SUPABASE_PASSWORD"),
    }


@st.cache_data(ttl=CACHE_TTL_SEGUNDOS, show_spinner="Carregando dados...")
def executar_consulta(sql: str, parametros: tuple | None = None) -> pd.DataFrame:
    """Executa uma consulta e devolve um DataFrame. Erros não ficam em cache."""
    conexao = None
    try:
        conexao = psycopg2.connect(**_parametros_conexao(), connect_timeout=10, sslmode="require")
        with conexao.cursor() as cursor:
            cursor.execute(sql, parametros)
            colunas = [descricao[0] for descricao in cursor.description]
            linhas = cursor.fetchall()
    except psycopg2.OperationalError as erro:
        raise ErroBanco(
            "Não foi possível conectar ao banco de dados. Verifique se ele está no ar "
            "e se as credenciais do `.env` estão corretas.",
            str(erro),
        ) from erro
    except psycopg2.Error as erro:
        raise ErroBanco(
            "O banco respondeu, mas a consulta falhou. A tabela pode não existir "
            "ou o `dbt run` pode não ter terminado.",
            str(erro),
        ) from erro
    finally:
        if conexao is not None:
            conexao.close()

    df = pd.DataFrame(linhas, columns=colunas)
    # NUMERIC do Postgres chega como Decimal (dtype object); converte para float.
    for coluna in df.columns:
        if df[coluna].dtype == object and df[coluna].map(lambda v: v is None or isinstance(v, Decimal)).all():
            df[coluna] = df[coluna].astype(float)
    return df


def carregar_tabela(tabela: str) -> pd.DataFrame:
    """Lê uma tabela gold inteira; em caso de erro mostra a mensagem e interrompe a página."""
    try:
        return executar_consulta(f"SELECT * FROM {tabela}")
    except ErroBanco as erro:
        st.error(str(erro))
        if erro.detalhe:
            with st.expander("Detalhes técnicos"):
                st.code(erro.detalhe)
        st.stop()
