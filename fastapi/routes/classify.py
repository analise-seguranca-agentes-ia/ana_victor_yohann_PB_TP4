from classifier import classificar
from limiter import limiter
from models.classify import PostClassifyRequest, PostClassifyResponse
from models.user import User, UserRole
from routes.responses import RESPONSE_401, RESPONSE_403_ROLE, RESPONSE_422
from security.rbac import RoleChecker

from fastapi import APIRouter, Depends, Request

classify_router = APIRouter(tags=["classify"])

allow_classify = RoleChecker(
    [UserRole.ADMIN.name.lower(), UserRole.DEFAULT.name.lower()]
)

CLASSIFY_RATE_LIMIT = "30/minute"


@classify_router.post(
    "/classify",
    response_model=PostClassifyResponse,
    summary="Classifica a intenção de um texto com o modelo treinado",
    description=(
        "Recebe `{\"text\": \"...\"}`, passa o texto pelo classificador da seção 4 "
        "do notebook (CountVectorizer com regressão logística) e retorna a "
        "intenção prevista com a sua probabilidade. Exige token JWT. "
        "O texto precisa ter entre 1 e 2000 caracteres, e campos além de `text` são "
        "rejeitados com 422. Limite de **30 requisições por minuto** por cliente.\n\n"
        "**Limitação conhecida.** Com o dataset atual o modelo tem desempenho "
        "equivalente ao acaso (acurácia de cerca de 20% e ROC AUC de cerca de 0,5). "
        "A probabilidade retornada não deve ser interpretada como confiança real."
    ),
    responses={
        **RESPONSE_401,
        **RESPONSE_403_ROLE,
        **RESPONSE_422,
        429: {
            "description": "Limite de 30 requisições por minuto excedido.",
            "content": {"application/json": {"example": {"error": "Rate limit exceeded: 30 per 1 minute"}}},
        },
    },
)
@limiter.limit(CLASSIFY_RATE_LIMIT)
async def classify_text(
    request: Request,
    body: PostClassifyRequest,
    current_user: User = Depends(allow_classify),
) -> PostClassifyResponse:
    return PostClassifyResponse(**classificar(body.text))
