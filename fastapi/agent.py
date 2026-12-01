from __future__ import annotations

import json
import os
from typing import Any

import httpx
from agents import Agent, function_tool

CLASSIFY_API_URL = os.getenv("CLASSIFY_API_URL", "http://127.0.0.1:8000/classify")

# /classify is protected by the project's JWT / Role based dependecy.
# Set this to a valid JWT token.
CLASSIFY_API_TOKEN = os.getenv("CLASSIFY_API_TOKEN", "").strip()

@function_tool
async def classify_customer_intent(ticket_text: str) -> str:
    """Classify a customer-support ticket by calling the existent POST /classify API.

    Args:
        ticket_text: The customer's ticket text, between 1 and 2000 characters.

    Returns:
        The API's JSON classification result, or a JSON-formatted error.
    """

    normalized_text = ticket_text.strip()

    if not normalized_text:
        return json.dumps(
            {"error": "O texto do ticket não pode estar vazio."},
            ensure_ascii=False
        )

    if len(normalized_text) > 2000:
        return json.dumps({"error": "O texto do ticket deve ter no máxiomo 2000 caracteres."}, ensure_ascii=False)

    if not CLASSIFY_API_TOKEN:
        return json.dumps({
            "error": "CLASSIFY_API_TOKEN não foi encontrado.",
            "message": (
                "A API /classify exige um token JWT válido de um usuário com acesso ",
                "administrador ou padrão. Configure CLASSIFY_API_TOKEN para continuar."
            )
        })

    headers = {"Authorization": f"Bearer {CLASSIFY_API_TOKEN}"}
    payload = {"text": normalized_text}

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                CLASSIFY_API_URL,
                json=payload,
                headers=headers
            )

            print(f"[CLASSIFY TOOL] HTTP {response.status_code}")

            if response.is_error:
                print(f"[CLASSIFY TOOL] Response: {response.text}")

            response.raise_for_status()

    except httpx.HTTPStatusError as exc:
        return json.dumps({
            "error": "HTTP error from classification API",
            "status_code": exc.response.status_code,
            "details": exc.response.text
        }, ensure_ascii=False)

    except httpx.RequestError as exc:
        print(f"[CLASSIFY TOOL] Connection error: {repr(exc)}")

        return json.dumps({
            "error": "Connection error",
            "details": str(exc),
            "exception": type(exc).__name__,
            "endpoint": CLASSIFY_API_URL
        }, ensure_ascii=False)

    try:
        result: Any = response.json()
    except ValueError:
        return json.dumps({"error": "A API retornou uma resposta que não é JSON válido."}, ensure_ascii=False)

    return json.dumps(result, ensure_ascii=False)

support_agent = Agent(
    name="Customer Support Assistant",
    instructions="""
    Você é um assistente virtual de atendimento ao cliente. Responda sempre em português brasileiro, com educação, empatia e clareza.\n
    Quando o usuário apresentar um novo problema de atendimento ou pedir a classificação de um ticket, você DEVE chamar a ferramenta classify_customer_intent com o texto fornecido. 
    Não adivinhe a intenção por conta própria e não invente resultados.
    Para perguntas de acompanhamento sobre uma classificação anterior, use o histórico da conversa e não chame a ferramenta novamente, a menos que o usuário forneça um novo texto ou peça explicitamente outra classificação.\n\n
    A ferramenta consulta um classificador experimental. A API informa que o desempenho atual é próximo ao acaso (acurácia em torno de 20% e ROC AUC em torno de 0,5). Portanto, trate a intenção retornada apenas como uma previsão não confiável, que precisa de validação humana. Nunca apresente os campos probability ou probabilities como confiança real, certeza ou evidência de que a intenção está correta.
    Não apresente esses números espontaneamente. Se o usuário perguntar sobre eles, explique essa limitação claramente.\n\n
    Se a ferramenta retornar um erro, informe que não foi possível realizar a classificação; não invente uma categoria nem diga que a solicitação foi classificada. Explique o resultado em linguagem simples e não afirme que o problema do cliente foi resolvido.\n\n
    Não invente políticas, prazos, reembolsos ou garantias da empresa. Quando apropriado, sugira informações gerais que o cliente pode fornecer ao atendente.
    Nunca solicite senhas, códigos de segurança ou o número completo de um cartão.
    """,
    tools=[classify_customer_intent]
)