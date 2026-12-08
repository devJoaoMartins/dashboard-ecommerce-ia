"""Teste de fumaça: roda as 3 páginas com um banco falso (sem credenciais nem rede).

Uso (a partir de case-01-dashboard/):
    python testes/teste_fumaca.py
Sai com código 1 se alguma página gerar erro.
"""

import datetime as dt
import os
import random
import sys
from decimal import Decimal
from pathlib import Path

import psycopg2
import streamlit as st
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
DIAS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
random.seed(1)


def _vendas():
    colunas = ["data_venda", "mes_venda", "dia_semana_nome", "hora_venda",
               "receita_total", "total_vendas", "total_clientes_unicos"]
    linhas = []
    for d in range(60):
        dia = dt.date(2025, 12, 1) + dt.timedelta(days=d)
        for hora in random.sample(range(24), 8):
            linhas.append((dia, Decimal(dia.month), DIAS[dia.weekday()], Decimal(hora),
                           random.uniform(100, 5000), random.randint(1, 30), random.randint(1, 20)))
    return colunas, linhas


def _clientes():
    colunas = ["cliente_id", "nome_cliente", "estado", "segmento_cliente",
               "receita_total", "ticket_medio", "ranking_receita"]
    linhas = []
    for i in range(50):
        receita = random.uniform(100, 50000)
        segmento = "VIP" if receita > 40000 else ("TOP_TIER" if receita > 20000 else "REGULAR")
        linhas.append((str(i), f"Cliente {i}", random.choice(["SP", "RJ", "MG"]), segmento, receita, receita / 10))
    linhas.sort(key=lambda linha: -linha[4])
    return colunas, [linha + (posicao + 1,) for posicao, linha in enumerate(linhas)]


def _pricing():
    colunas = ["produto_id", "nome_produto", "categoria", "nosso_preco", "preco_maximo_concorrentes",
               "diferenca_percentual_vs_media", "classificacao_preco", "quantidade_total", "receita_total"]
    classes = ["MAIS_CARO_QUE_TODOS", "ACIMA_DA_MEDIA", "NA_MEDIA", "ABAIXO_DA_MEDIA", "MAIS_BARATO_QUE_TODOS"]
    linhas = [
        (str(i), f"Produto {i}", random.choice(["Eletrônicos", "Casa", "Moda"]), 199.9, 189.9,
         random.uniform(-20, 20), random.choice(classes), Decimal(random.randint(0, 500)), random.uniform(0, 9000))
        for i in range(40)
    ]
    return colunas, linhas


DADOS = {"vendas_temporais": _vendas(), "clientes_segmentacao": _clientes(), "precos_competitividade": _pricing()}


class CursorFalso:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def execute(self, sql, parametros=None):
        tabela = next(nome for nome in DADOS if nome in sql)
        self._colunas, self._linhas = DADOS[tabela]
        self.description = [(coluna,) for coluna in self._colunas]

    def fetchall(self):
        return self._linhas


class ConexaoFalsa:
    def cursor(self):
        return CursorFalso()

    def close(self):
        pass


def _verificar(app, cenario, falhas):
    erros = [e.value for e in app.exception] + [e.value for e in app.error]
    metricas = [(m.label, m.value) for m in app.metric]
    status = "OK " if not erros else "ERRO"
    print(f"[{status}] {cenario}: {metricas}")
    if erros:
        falhas.append((cenario, erros))


def main():
    os.environ["DATABASE_URL"] = "postgresql://falso"  # impede o uso do .env real
    falhas = []

    psycopg2.connect = lambda *a, **kw: ConexaoFalsa()
    app = AppTest.from_file(APP, default_timeout=60).run()
    _verificar(app, "Vendas", falhas)
    app.selectbox[0].set_value(app.selectbox[0].options[1]).run()
    _verificar(app, "Vendas (filtro de mês)", falhas)

    app.sidebar.radio[0].set_value("Clientes").run()
    _verificar(app, "Clientes", falhas)
    app.selectbox[0].set_value("VIP").run()
    _verificar(app, "Clientes (filtro VIP)", falhas)

    app.sidebar.radio[0].set_value("Pricing").run()
    _verificar(app, "Pricing", falhas)
    app.multiselect[0].set_value(["Casa"]).run()
    _verificar(app, "Pricing (filtro Casa)", falhas)

    # Banco fora do ar: deve aparecer mensagem amigável, sem exceção.
    def recusar(*a, **kw):
        raise psycopg2.OperationalError("conexão recusada")

    psycopg2.connect = recusar
    st.cache_data.clear()
    app = AppTest.from_file(APP, default_timeout=60).run()
    mensagens = [e.value for e in app.error]
    amigavel = any("Não foi possível conectar" in m for m in mensagens) and not app.exception
    print(f"[{'OK ' if amigavel else 'ERRO'}] Banco fora do ar: {mensagens}")
    if not amigavel:
        falhas.append(("Banco fora do ar", mensagens))

    if falhas:
        print(f"\n{len(falhas)} cenário(s) com falha.")
        sys.exit(1)
    print("\nTodos os cenários passaram.")


if __name__ == "__main__":
    main()
