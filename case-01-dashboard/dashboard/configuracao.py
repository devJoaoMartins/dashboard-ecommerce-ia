"""Constantes compartilhadas: tabelas de origem, cache, cores e nomes de calendário."""

TITULO_APP = "E-commerce Analytics"

# Data Marts gold (gerados pelo dbt no Supabase)
TABELA_VENDAS = "public_gold_sales.vendas_temporais"
TABELA_CLIENTES = "public_gold_cs.clientes_segmentacao"
TABELA_PRICING = "public_gold_pricing.precos_competitividade"

# Os dados gold mudam a cada `dbt run`: cache curto, com botão para forçar atualização.
CACHE_TTL_SEGUNDOS = 60

# Usadas quando DATABASE_URL não está definida.
VARIAVEIS_BANCO = ["SUPABASE_HOST", "SUPABASE_PORT", "SUPABASE_DB", "SUPABASE_USER", "SUPABASE_PASSWORD"]

# Cores (as mesmas em todas as páginas)
COR_PRIMARIA = "#2563eb"
COR_POSITIVA = "#16a34a"  # mais barato / bom para o negócio
COR_NEGATIVA = "#dc2626"  # mais caro / alerta
COR_NEUTRA = "#94a3b8"

ORDEM_SEGMENTOS = ["VIP", "TOP_TIER", "REGULAR"]
CORES_SEGMENTO = {"VIP": "#7c3aed", "TOP_TIER": COR_PRIMARIA, "REGULAR": COR_NEUTRA}

CORES_CLASSIFICACAO_PRECO = {
    "MAIS_CARO_QUE_TODOS": COR_NEGATIVA,
    "ACIMA_DA_MEDIA": "#f97316",
    "NA_MEDIA": COR_NEUTRA,
    "ABAIXO_DA_MEDIA": "#4ade80",
    "MAIS_BARATO_QUE_TODOS": COR_POSITIVA,
}

DIAS_SEMANA = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"]
NOMES_MESES = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]
