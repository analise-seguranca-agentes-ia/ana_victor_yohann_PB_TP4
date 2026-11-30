from pydantic import BaseModel, ConfigDict, Field

MAX_TEXT_LENGTH = 2000


class PostClassifyRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    text: str = Field(
        min_length=1,
        max_length=MAX_TEXT_LENGTH,
        description="Texto do ticket escrito pelo cliente, com 1 a 2000 caracteres.",
        examples=["I was charged twice for my order and I want my money back."],
    )


class PostClassifyResponse(BaseModel):
    intent: str = Field(description="Intenção prevista (`Ticket Type`).")
    probability: float = Field(
        ge=0, le=1, description="Probabilidade atribuída pelo modelo à intenção prevista."
    )
    probabilities: dict[str, float] = Field(
        description="Probabilidade atribuída a cada uma das cinco classes."
    )
