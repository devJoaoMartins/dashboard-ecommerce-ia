"""Formatação no padrão brasileiro e utilitários de calendário."""

import math
import unicodedata

from dashboard.configuracao import DIAS_SEMANA, NOMES_MESES

VALOR_AUSENTE = "—"


def _ausente(valor) -> bool:
    return valor is None or (isinstance(valor, float) and math.isnan(valor))


def _numero_br(valor: float, casas: int) -> str:
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def formatar_moeda(valor, casas: int = 2) -> str:
    """1234567.891 -> 'R$ 1.234.567,89'."""
    return VALOR_AUSENTE if _ausente(valor) else f"R$ {_numero_br(float(valor), casas)}"


def formatar_inteiro(valor) -> str:
    """1234 -> '1.234'."""
    return VALOR_AUSENTE if _ausente(valor) else _numero_br(float(valor), 0)


def formatar_percentual(valor) -> str:
    """Valor já em pontos percentuais: 3.2 -> '+3,2%'."""
    if _ausente(valor):
        return VALOR_AUSENTE
    sinal = "+" if valor > 0 else ""
    return f"{sinal}{_numero_br(float(valor), 1)}%"


def _remover_acentos(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))


def indice_dia_semana(nome) -> int:
    """Posição do dia na semana (Segunda = 0), ignorando acentos e sufixos como '-feira'."""
    chave = _remover_acentos(str(nome)).lower()
    for indice, dia in enumerate(DIAS_SEMANA):
        if chave.startswith(dia[:3]):
            return indice
    return len(DIAS_SEMANA)


def nome_mes(valor) -> str:
    """1 -> 'Janeiro'; valores fora de 1..12 são exibidos como texto."""
    if isinstance(valor, (int, float)) and not _ausente(valor) and 1 <= int(valor) <= 12:
        return NOMES_MESES[int(valor) - 1]
    return str(valor)
