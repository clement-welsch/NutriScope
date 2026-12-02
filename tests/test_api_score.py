"""Vérifie le contrat HTTP connu de la route de prédiction du Nutri-Score."""

import pytest
from fastapi.testclient import TestClient

from src.api.main import app


@pytest.fixture
def client():
    with TestClient(app) as client_api:
        yield client_api


@pytest.mark.parametrize("code", ["1234567", "123456789012345", "1234567a"])
def test_score_refuse_un_code_invalide(client, code):
    reponse = client.get(f"/produits/{code}/score")

    assert reponse.status_code == 422
    erreurs = reponse.json()["detail"]
    assert any(erreur["loc"] == ["path", "code"] for erreur in erreurs)
