# Dashboard E-commerce com IA

Dashboard em **Streamlit** para três diretores de um e-commerce acompanharem vendas, clientes e competitividade de preços. Os dados vêm dos Data Marts *gold* de um PostgreSQL no **Supabase**, gerados pelo dbt.

> 🤖 **Projeto desenvolvido com IA.** Todo o código, a documentação e a publicação foram feitos com o **Claude Code** (agente de programação da Anthropic, modelo Claude Opus 5.5), seguindo uma especificação escrita em linguagem natural. O papel humano foi definir o objetivo, aprovar o plano, fornecer as credenciais e revisar o resultado. A seção [Como a IA foi usada](#como-a-ia-foi-usada) detalha cada etapa.

---

## O que o dashboard mostra

| Página | Público | Fonte (Supabase) | Conteúdo |
| --- | --- | --- | --- |
| **Vendas** | Diretor Comercial | `public_gold_sales.vendas_temporais` | Receita total, total de vendas, ticket médio e clientes únicos; receita diária, receita por dia da semana e vendas por hora. Filtro por mês. |
| **Clientes** | Diretora de Customer Success | `public_gold_cs.clientes_segmentacao` | Total de clientes, clientes VIP, receita VIP e ticket médio; distribuição e receita por segmento, top 10 clientes, clientes por estado e tabela detalhada com filtro por segmento. |
| **Pricing** | Diretor de Pricing | `public_gold_pricing.precos_competitividade` | Produtos monitorados, mais caros e mais baratos que todos os concorrentes, diferença média vs mercado; posicionamento de preço, competitividade por categoria, competitividade x volume e tabela de produtos em alerta. Filtro por categoria. |

Números no formato brasileiro (`R$ 1.234.567,89`), cores consistentes entre as páginas e um botão **🔄 Atualizar dados** para ver o resultado de um novo `dbt run` na hora.

## Como rodar

Requisitos: Python 3.10+ e acesso a um projeto Supabase com as tabelas gold.

```bash
cd case-01-dashboard
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # Linux/macOS: cp .env.example .env
# edite o .env e preencha DATABASE_URL com a connection string do Supabase
streamlit run app.py              # abre em http://localhost:8501
```

A connection string fica em **Project Settings → Database → Connection string** no Supabase. Use o host do *pooler* (`aws-1-<regiao>.pooler.supabase.com`): o host direto (`db.<project-ref>.supabase.co`) só responde em IPv6.

### Teste

```bash
python testes/teste_fumaca.py
```

O teste roda as três páginas e os filtros com um **banco falso** (não precisa de credenciais nem de rede). Ele também simula o banco fora do ar e confere que aparece uma mensagem amigável, e não um erro técnico.

## Estrutura

```
.
├── README.md
├── CLAUDE.md                  # instruções para o Claude Code trabalhar no repositório
├── docs/
│   └── prd.md                 # especificação (PRD) que guiou o desenvolvimento
├── .mcp.json                  # servidor MCP do Supabase
├── skills-lock.json           # skills de agente instaladas (origem e versão)
└── case-01-dashboard/
    ├── app.py                 # ponto de entrada: configuração e navegação
    ├── requirements.txt
    ├── .env.example           # modelo das variáveis de ambiente
    ├── dashboard/
    │   ├── configuracao.py    # tabelas, cache, cores
    │   ├── banco.py           # conexão, consultas e erros amigáveis
    │   ├── formatacao.py      # formato brasileiro (moeda, inteiro, %)
    │   ├── componentes.py     # gráficos e linha de KPIs
    │   └── paginas/
    │       ├── vendas.py
    │       ├── clientes.py
    │       └── pricing.py
    └── testes/
        └── teste_fumaca.py
```

**Stack:** Python, Streamlit, pandas, Plotly, psycopg2, python-dotenv, PostgreSQL (Supabase), dbt (camada de dados, fora deste repositório).

---

## Como a IA foi usada

O projeto foi feito em uma única sessão do **Claude Code**, no Windows. As etapas abaixo seguem a ordem em que aconteceram.

### 1. Especificação em linguagem natural (PRD)

O ponto de partida foi o [`docs/prd.md`](docs/prd.md): um documento em português que descreve os três diretores, as tabelas de origem, cada KPI com sua fórmula, cada gráfico com eixos e título, e os requisitos não funcionais (sem cache agressivo, formato brasileiro, tratamento de erros). O agente tratou o PRD como fonte da verdade durante todo o trabalho.

### 2. Skills de agente

**Skills** são pacotes de instruções que o agente carrega quando a tarefa se encaixa nelas. Foram instaladas as skills oficiais do Supabase:

```bash
npx skills add supabase/agent-skills -a claude-code
```

| Skill | Para que serve |
| --- | --- |
| `supabase` | Boas práticas para qualquer tarefa com Supabase: banco, Auth, CLI, servidor MCP, diagnóstico de erros. |
| `supabase-postgres-best-practices` | Regras de Postgres mantidas pelo Supabase: modelagem, consultas, índices, segurança (RLS) e desempenho. |

As versões ficam registradas no [`skills-lock.json`](skills-lock.json). A pasta `.claude/skills/` não vai para o repositório porque é conteúdo de terceiros; o comando acima a recria. Na instalação, a verificação de segurança do instalador classificou a skill `supabase` como risco **médio** (Snyk) e a outra como risco baixo. Vale ler as skills antes de usar, já que elas rodam com as permissões do agente.

### 3. Servidor MCP do Supabase

O **MCP** (Model Context Protocol) permite que o agente use serviços externos como ferramentas. O [`.mcp.json`](.mcp.json) configura o servidor MCP oficial do Supabase (`https://mcp.supabase.com/mcp`), ligado ao projeto, com acesso a documentação, banco de dados, funções, branches e depuração.

Neste projeto o servidor MCP ficou **configurado, mas desativado** nas configurações locais do Claude Code. Toda a leitura do banco feita pelo agente (conferir schemas e validar KPIs) foi via consultas SQL diretas com `psycopg2`, usando as credenciais do `.env`. Quem clonar o repositório pode ativar o MCP no Claude Code; o login é feito pelo navegador, com a conta do Supabase.

### 4. `CLAUDE.md` com `/init`

O comando `/init` do Claude Code analisou o repositório e gerou o [`CLAUDE.md`](CLAUDE.md): um guia com comandos, arquitetura e regras do projeto, que futuras sessões do agente leem automaticamente. Ele foi atualizado a cada etapa.

### 5. Planejamento antes do código

Com o **modo de planejamento** (`/plan`), o agente leu o PRD e escreveu um plano de implementação antes de tocar no código. O plano definia a estrutura de arquivos, a estratégia de conexão e cache, os formatos brasileiros, cada página e o roteiro de verificação. A implementação só começou depois da aprovação humana.

### 6. Implementação e verificação

- **Teste com banco falso:** antes de ter credenciais, o agente rodou o app com o executor de testes do Streamlit e dados falsos. Isso encontrou um bug real: colunas `NUMERIC` do Postgres chegavam como `Decimal` e quebravam o gráfico de dispersão.
- **Credenciais:** a primeira senha fornecida foi recusada pelo Supabase. O agente diagnosticou o erro de autenticação (o host e a rede estavam certos) e indicou como gerar uma senha nova.
- **Schema real:** com a conexão funcionando, o agente consultou o `information_schema` e confirmou que todas as colunas usadas existem com os nomes do PRD.
- **KPIs conferidos:** os números do dashboard foram comparados com consultas SQL diretas no banco, por exemplo a receita total (R$ 974.077,28) e a receita VIP (R$ 964.412).
- **Ambiguidades do PRD:** onde a especificação era ambígua, o agente tomou uma decisão e a documentou (veja abaixo).

### 7. Refatoração e publicação

O app, que começou em um único `app.py` como o PRD pedia, foi dividido em módulos (`banco`, `formatacao`, `componentes`, uma página por arquivo), com código e comentários traduzidos para o português. Antes da publicação, o agente tirou as credenciais reais do `.env.example` e configurou o `.gitignore` para nunca enviar o `.env`. Por fim, criou o repositório e enviou o código com o GitHub CLI (`gh`).

---

## Decisões de interpretação

| Ponto ambíguo no PRD | Decisão |
| --- | --- |
| **Clientes Únicos**: "SUM ponderado ou MAX por dia" | A tabela tem uma linha por dia e hora. Somar tudo contaria o mesmo cliente várias vezes no dia, então o app usa o maior valor de cada dia e soma entre os dias. |
| Coluna de classificação citada como `classificacao` e `classificacao_preco` | O app usa `classificacao_preco` (a coluna real) e cai para `classificacao` se a primeira não existir. |
| "Sem cache agressivo" | Cache de 60 segundos, mais o botão **Atualizar dados**, que limpa o cache. |

## Observações sobre os dados

Encontradas na validação; são da camada dbt, não do dashboard:

- **Segmentação de clientes:** 49 dos 50 clientes estão como VIP e nenhum como REGULAR. A regra de segmentação no dbt provavelmente usa um limite baixo demais.
- **Período:** só há vendas de dezembro e janeiro. O filtro de mês usa só o número do mês (sem o ano), então "Janeiro" aparece antes de "Dezembro".
