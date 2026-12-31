🚀 DataPilot

Dashboard interativo de análise de vendas com um agente de IA integrado, construído com **Streamlit**, **Plotly**, **Pandas** e **OpenRouter**.

O **DataPilot** permite explorar indicadores consolidados de vendas (receita, pedidos, ticket médio, taxa de cancelamento, entre outros) e conversar com os dados em linguagem natural — o modelo de IA consulta métricas calculadas em tempo real via *tool calling*, sem inventar números.

---

## 📌 O que o DataPilot faz

- **Painel de vendas:** visão consolidada de receita total, pedidos concluídos, ticket médio e receita por mês, com filtro por categoria na barra lateral.
- **Gráfico de receita mensal:** série temporal de receita dos pedidos concluídos, com preenchimento em área.
- **Converse com os dados:** chat em português do Brasil onde você faz perguntas como *"Qual foi a receita total?"*, *"Qual a taxa de cancelamento?"* ou *"Qual a receita média por cliente?"* — e o agente responde usando apenas os dados calculados.
- **Contexto respeita o filtro:** a métrica calculada é sempre aplicada sobre o DataFrame filtrado (categoria selecionada no sidebar), tanto no painel quanto no chat.

---

## 🗂️ De onde vêm os dados

Os dados utilizados no projeto são **dados de vendas fictícios/de estudo** (projeto de bootcamp), originalmente disponibilizados em arquivos CSV e JSON.

**Pipeline de dados:**

1. **`data_raw/`** — dados brutos (`sales.csv`, `dados_empresaA.json`, `dados_empresaB.csv`).
2. **`scripts/etl_bootcamp_santander.py`** — script de ETL que lê, limpa e combina os dados brutos.
3. **`data_processed/sales_clean.csv`** — arquivo final tratado, com colunas como:
   - `pedido_id`, `cliente_id`, `status` (`concluido` / `cancelado`)
   - `categoria`, `quantidade`, `receita`, `mes`
4. **`scripts/metricas_bootcamp_santander.py`** — classe `Metricas` que encapsula os cálculos (receita total, ticket médio, taxa de cancelamento, receita mensal, receita média por cliente, etc.) sobre o DataFrame filtrado.

> ⚠️ O caminho do CSV está fixo no código (`/home/felip/Documentos/pipeline_dados/data_processed/sales_clean.csv`). Ao clonar em outra máquina, ajuste o caminho em `scripts/ui_bootcamp_santander.py` e `scripts/metricas_bootcamp_santander.py` — ou melhor, mova para uma variável de ambiente `SALES_CSV_PATH`.

---

## Melhoria escolhida
Uma métrica nova de receita média por cliente.


## ⚙️ Instalação e configuração

### Pré-requisitos

- Python 3.11+ (o projeto usa `uv`, mas `pip` também funciona)
- Conta no [OpenRouter](https://openrouter.ai/) e uma **API key** (`sk-or-v1-...`)

### 1. Clonar o repositório

```bash
git clone https://github.com/menesesfelipe/Bootcamp-An-lise-Inteligente-de-Dados-com-Agentes-de-IA.git
cd Bootcamp-An-lise-Inteligente-de-Dados-com-Agentes-de-IA


### 2. Criar o ambiente e instalar dependências
uv sync

### 3. Configurar as variáveis de ambiente
Crie um arquivo .env na raiz do projeto

 - exemplo
OPENROUTER_API_KEY=sk-or-v1-sua_chave_aqui
OPENROUTER_MODEL=~recursive/flint-latest:free

### 4. Rodar o app
uv run streamlit run scripts/main.py


Ferramentas disponíveis ao modelo
O agente (scripts/llm.py) pode chamar as seguintes funções via tool calling do OpenRouter. Todas operam sobre o DataFrame filtrado pelo usuário:


Fluxo do agente:

1. O modelo recebe a pergunta + as definições das ferramentas.

2. Se precisar de dados, retorna tool_calls com o nome da ferramenta.

3. O código executa execute_tool(name, df) e devolve o resultado em JSON.

4. O modelo formula a resposta final em pt-BR, sem inventar dados.

Se o modelo escolhido não suportar tool calling (comum em modelos :free), o código cai automaticamente num fallback: monta o contexto completo (build_data_context) e envia num único prompt (build_prompt). Assim o chat continua funcionando mesmo sem ferramentas.


lock
🛠️ Stack
Streamlit — UI e navegação multipágina
Plotly — gráficos interativos
Pandas — manipulação de dados
OpenRouter — acesso ao LLM (via SDK openrouter)
uv — gerenciamento de ambiente e dependências




📄 Licença
Projeto desenvolvido para fins de estudo (Bootcamp Santander — Análise Inteligente de Dados com Agentes de IA). Sinta-se livre para usar como referência.