# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Visão geral

Projeto guiado por especificação: a fonte da verdade é `docs/prd.md`. O Case 1 (dashboard Streamlit) está em `case-01-dashboard/`. Código, comentários e textos da interface ficam em **português**; os nomes de tabelas e colunas são os do banco.

O PRD cita um `database.md` com os schemas completos, mas ele não está no repositório. Os nomes de colunas usados no app foram conferidos no banco real via `information_schema` e batem com o PRD.

## Comandos

A partir de `case-01-dashboard/`:

```bash
python -m venv .venv && .venv/Scripts/python -m pip install -r requirements.txt
cp .env.example .env                       # preencher DATABASE_URL
.venv/Scripts/streamlit run app.py          # http://localhost:8501
.venv/Scripts/python testes/teste_fumaca.py # teste de fumaça com banco falso (sai com 1 se falhar)
```

O teste de fumaça usa `streamlit.testing.v1.AppTest` com `psycopg2.connect` trocado por uma conexão falsa. Ao adicionar cenários, chame `st.cache_data.clear()` entre eles, senão o cache esconde falhas.

## Arquitetura (`case-01-dashboard/`)

- `app.py`: ponto de entrada. Configura a página, carrega o `.env` ao lado dele e despacha para a página escolhida na sidebar (`dashboard.paginas.PAGINAS`).
- `dashboard/banco.py`: `executar_consulta()` abre uma conexão psycopg2 por consulta (`sslmode=require`, timeout de 10 s), converte colunas `Decimal` para float e fica em `st.cache_data(ttl=60)`. Erros viram `ErroBanco` (mensagem amigável + detalhe técnico); `carregar_tabela()` mostra com `st.error` e chama `st.stop()`. Erros nunca ficam em cache.
- Conexão: usa `DATABASE_URL` se existir; senão `SUPABASE_HOST/PORT/DB/USER/PASSWORD`. O host direto do Supabase só responde em IPv6; em IPv4 use o pooler (`aws-1-<regiao>.pooler.supabase.com`, usuário `postgres.<project-ref>`).
- `dashboard/paginas/{vendas,clientes,pricing}.py`: cada uma expõe `renderizar()`, carrega a tabela gold inteira e filtra/agrega em pandas (os marts são pequenos).
- `dashboard/configuracao.py`: tabelas, TTL do cache e as cores compartilhadas por todas as páginas.
- `dashboard/formatacao.py`: formatos brasileiros (`formatar_moeda`, `formatar_inteiro`, `formatar_percentual`). `dashboard/componentes.py`: `exibir_grafico()` aplica `separators=",."` em todo gráfico plotly; `exibir_kpis()` monta a linha de métricas.

## Restrições do PRD

- **Sem cache agressivo**: os gold mudam a cada `dbt run`. O botão "Atualizar dados" limpa o cache.
- Mensagem amigável quando o banco está fora do ar.
- Formato brasileiro: `R$ 1.234.567,89`.
- `layout="wide"`; cores consistentes entre as páginas.
- Dias da semana de Segunda a Domingo (comparação sem acento, por prefixo). Competitividade por categoria: verde para diferença negativa (mais barato), vermelho para positiva (mais caro).

## Decisões de interpretação (o PRD era ambíguo)

- **Clientes Únicos** (Vendas): a tabela tem uma linha por dia e hora; usa `MAX(total_clientes_unicos)` por `data_venda`, somado entre os dias.
- **Coluna de classificação** (Pricing): o PRD cita `classificacao` e `classificacao_preco`; o app usa `classificacao_preco` se existir.
- `diferenca_percentual_vs_media` está em pontos percentuais (3.2 → `+3,2%`).

## Ferramentas

- `.mcp.json` define o servidor MCP oficial do Supabase; ele está desativado em `.claude/settings.local.json` (arquivo local, fora do git).
- Skills do projeto (`.claude/skills/`, fora do git, listadas em `skills-lock.json`): `supabase` e `supabase-postgres-best-practices`. Reinstale com `npx skills add supabase/agent-skills -a claude-code`.
