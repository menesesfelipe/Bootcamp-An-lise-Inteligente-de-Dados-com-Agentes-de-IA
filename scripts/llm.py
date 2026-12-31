import json
import os
from decimal import Decimal
from typing import Any, cast
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from metricas_bootcamp_santander import Metricas

DEFAULT_MODEL = "prime-intellect/intellect-4:free"
MAX_TOOL_ROUNDS = 5

load_dotenv()

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name":"resumo_vendas",
            "description": "Retorna os principais indicadores consolidados das vendas.",
            "parameters": {"type": "object", "properties": {}}
        },
    },
    {
        "type": "function",
        "function": {
            "name": "renda_mensal",
            "description": "Retorna a receita de pedidos concluidos agrupada por mês",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name":"taxa_cancelamento",
            "description": "Retorna a taxa de cancelamento dos pedidos, em percentual",
            "parameters":{"type": "object", "properties": {}},
        },
    },
    
    {
        "type": "function",
        "function": {
            "name": "receita_media_por_cliente",
            "description": "Retorna a receita média por cliente único (receita total dividida pelo número de clientes únicos).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

def execute_tool(name: str, df: pd.DataFrame) -> dict[str, object]:
    metricas = Metricas(df)
    
    tools: dict[str, callable[[], dict[str, object]]] = {
        "resumo_vendas": lambda: {
            "pedidos_concluidos": len(metricas.pedidos_concluidos()),
            "receita_total": float(metricas.receita_total()),
            "total_pedidos_concluidos": metricas.total_pedidos_concluidos(),
            "produtos_vendidos": metricas.produtos_vendidos(),
            "clientes_unicos": metricas.clientes_unicos(),
            "valor_ticket_medios": float(metricas.valor_medio_ticket()),  
        },
        "renda_mensal": lambda: {
            "renda_mensal": metricas.renda_mensal().to_dict(orient="records")
        },
        "taxa_cancelamento": metricas.taxa_cancelamento(),
        
        "receita_media_por_cliente": lambda: {
        "receita_media_por_cliente": float(metricas.receita_media_por_cliente()),
},
    }
    tool = tools.get(name)
    if tool is None:
        return {"error": f"Ferramenta desconhecida: {name}"}

    try:
        return tool()
    except Exception as exc:
        return {"error": f"Falha ao executar {name}: {exc}"}

    
def run_agent(client: OpenRouter, question: str, df: pd.DataFrame) -> str:
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "Você é um agente de análise de vendas. responda em português do Brasil, "
                "sem inventar dados. Use as ferramentas quando precisar de dados; elas são "
                "a unica fonte permitida."
            ),
        },
        {"role": "user", "content":question},
    ]

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.send(
            model=os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )

        if not response.choices:
            return "O modelo não retornou respostas"

        message = response.choices[0].message
        tool_calls = message.tool_calls or []
        if not tool_calls:
            content = message.content
            return content if isinstance(content, str) else (
                "O modelo não retornou uma resposta valida."
            )

        #Anexa a mensagem do assistente (com tool_calls) ao historico
        messages.append(
            cast(
                dict[str, Any],
                message.model_dump(exclude_none=True),
            )
        )

        for tool_call in tool_calls:
            try:
                json.loads(tool_call.function.arguments or "{}")
            except json.JSONDecodeError:
                result: dict[str, object] = {
                    "error": "Argumentos inválidos para a ferramenta."
                }
            else:
                result = execute_tool(tool_call.function.name, df)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(
                        result, ensure_ascii=False, default=_json_default
                    ),
                }
            )

    return "Não foi possivel concluir a análise no número permitido de consultas."

def build_data_context(df: pd.DataFrame) -> dict[str, object]:
    metricas = Metricas(df)
    renda_por_mes = metricas.renda_mensal().to_dict(orient="records")
    return {
        "pedidos_concluidos": len(metricas.pedidos_concluidos()),
        "receita_total": float(metricas.receita_total()),
        "total_pedidos_concluidos": metricas.total_pedidos_concluidos(),
        "produtos_vendidos": metricas.produtos_vendidos(),
        "clientes_unicos": metricas.clientes_unicos(),
        "valor_ticket_medios": float(metricas.valor_medio_ticket()),
        "receita_media_por_cliente": float(metricas.receita_media_por_cliente()),
        "taxa_cancelamento": metricas.taxa_cancelamento(),
        "renda_mensal": renda_por_mes
    }        


def build_prompt(question: str, data_contex: dict[str, object]) -> str:
    data = json.dumps(data_contex, ensure_ascii=False, default=_json_default)
    return  (
        "Você é um assistente de análise de vendas.\n"
        "Responda em português do Brasil, de forma clara e sem inventar dados.\n"
        "Use apenas os dados calculados abaixo. Se não forem suficientes para "
        "responder, diga que não sabe com base nos dados fornecidos.\n\n"
        f"Pergunta: {question}\n"
        f"Dados calculados: {data}"
    )

def ask_openrouter(question: str, df: pd.DataFrame) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Defina OPENROUTER_API_KEY para conversar com os dados." 
    
    try:
        with OpenRouter(api_key=api_key) as client:
            try:
                return run_agent(client, question, df)
            except Exception as agent_exc:
                print(f"[agent fallback]{agent_exc}")

            response = client.chat.send(
                model = os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
                messages=[
                    {
                        "role": "user",
                        "content": build_prompt(question, build_data_context(df)),
                    }
                ],
            )

        if not response.choices:
            return "O modelo não encontrou respostas."
    
        content = response.choices[0].message.content
        if isinstance(content, str):
            return content
    
        return "O modelo não retornou uma resposta válida. Tente Novamente"
    except Exception as exc:
        print(f"[ask_openrouter]{exc}")
        return "Não foi possível conectar ao OpenRouter. Tente novamente"

#Serialização de tipos numpy/Decimal
def _json_default(value: object):
    if isinstance(value, Decimal):
        return str(value)
    elif isinstance(value, np.ndarray):
        return value.tolist()
    elif isinstance(value, np.integer):
        return int(value)
    elif isinstance(value, np.floating):
        return float(value)
    elif isinstance(value, np.bool_):
        return bool(value)
    raise TypeError(f"Unsupported values: {type(value).__name__}")

#contexto = build_data_context(df)

#for chave, valor in contexto.items():
#    print(
#        chave,
#        type(valor),
#        valor
#    )

#print(json.dumps(
#    contexto,
#    indent=4,
#    ensure_ascii=False,
#    default=_json_default
#))