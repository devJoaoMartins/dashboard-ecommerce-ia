"""Páginas do dashboard: cada módulo expõe uma função `renderizar()`."""

from dashboard.paginas import clientes, pricing, vendas

PAGINAS = {
    "Vendas": vendas.renderizar,
    "Clientes": clientes.renderizar,
    "Pricing": pricing.renderizar,
}
