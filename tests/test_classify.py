import pytest
from classifier import CLASSES
from models.classify import MAX_TEXT_LENGTH

from fastapi.testclient import TestClient

TEXTO_VALIDO = {"text": "I was charged twice for my order and I want my money back."}


def test_classify_without_token(client: TestClient, reset_rate_limit):
    response = client.post("/classify", json=TEXTO_VALIDO)

    assert response.status_code == 401


def test_classify_with_invalid_token(client: TestClient, reset_rate_limit):
    response = client.post(
        "/classify", json=TEXTO_VALIDO, headers={"Authorization": "Bearer token.invalido.aqui"}
    )

    assert response.status_code == 401


@pytest.mark.parametrize("headers_fixture", ["normal_user_headers", "admin_user_headers"])
def test_classify_returns_intent_and_probability(
    client: TestClient, reset_rate_limit, request, headers_fixture
):
    headers = request.getfixturevalue(headers_fixture)

    response = client.post("/classify", json=TEXTO_VALIDO, headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] in CLASSES
    assert 0 <= body["probability"] <= 1
    assert set(body["probabilities"]) == set(CLASSES)
    assert body["probability"] == max(body["probabilities"].values())
    assert sum(body["probabilities"].values()) == pytest.approx(1, abs=1e-3)


def test_classify_rejects_extra_fields(
    client: TestClient, reset_rate_limit, normal_user_headers: dict
):
    response = client.post(
        "/classify", json={**TEXTO_VALIDO, "intent": "Refund request"}, headers=normal_user_headers
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "extra_forbidden"


@pytest.mark.parametrize(
    "texto",
    ["", "     ", "a" * (MAX_TEXT_LENGTH + 1)],
    ids=["vazio", "so_espacos", "acima_do_limite"],
)
def test_classify_rejects_invalid_text(
    client: TestClient, reset_rate_limit, normal_user_headers: dict, texto: str
):
    response = client.post("/classify", json={"text": texto}, headers=normal_user_headers)

    assert response.status_code == 422


def test_classify_rate_limit(client: TestClient, reset_rate_limit, normal_user_headers: dict):
    for _ in range(30):
        response = client.post("/classify", json=TEXTO_VALIDO, headers=normal_user_headers)
        assert response.status_code == 200

    response = client.post("/classify", json=TEXTO_VALIDO, headers=normal_user_headers)

    assert response.status_code == 429
