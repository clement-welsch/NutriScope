"""API NutriScope (TP 23).

La route de prédiction du Nutri-Score est branchée. Les trois autres routes
exposent leur contrat et renvoient 501.

Lancer : uvicorn src.api.main:app --reload   puis ouvrir http://127.0.0.1:8000/docs
"""

import sys
from contextlib import asynccontextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if not __package__ and str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, HTTPException, Path, Query, Request

from src.api.schemas import AssistantAnswer, AssistantQuestion, Product, Score, Substitutes
from src.database.connection import lire_produit_par_code
from src.ml.nutriscore import charger_modele, predire_nutriscore
from src.ml.pretraitement import COLONNES_BDD_VERS_MODELE


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.modele_nutriscore = charger_modele(ROOT / "models" / "model.joblib")
    yield


app = FastAPI(
    lifespan=lifespan,
    title="API NutriScope",
    description="Fiche produit, Nutri-Score prédit, substituts plus sains et assistant.",
    version="0.1.0",
)

# Un code-barres = 8 à 14 chiffres. Sinon FastAPI renvoie 422 tout seul.
CODE = Path(pattern=r"^\d{8,14}$", description="Code-barres du produit", examples=["3017620422003"])

# Codes d'erreur communs, affichés dans Swagger.
ERREUR_404 = {404: {"description": "Produit inconnu"}}
ERREUR_501 = {501: {"description": "Fonctionnalité pas encore disponible"}}
ERREUR_503 = {503: {"description": "Assistant indisponible"}}


@app.get("/produits/{code}", response_model=Product, responses={**ERREUR_404, **ERREUR_501})
def lire_produit(code: str = CODE):
    raise HTTPException(status_code=501, detail="Fiche produit pas encore disponible")


@app.get(
    "/produits/{code}/score",
    response_model=Score,
    responses={404: {"description": "Produit inconnu ou sans données nutritionnelles exploitables"}},
)
def lire_score(request: Request, code: str = CODE):
    produit = lire_produit_par_code(code)

    if produit is None:
        raise HTTPException(status_code=404, detail=f"Produit {code} inconnu")

    nutriments = {colonne: produit[colonne] for colonne in COLONNES_BDD_VERS_MODELE}
    if all(valeur is None for valeur in nutriments.values()):
        raise HTTPException(status_code=404, detail=f"Produit {code} sans données nutritionnelles exploitables")

    grade, confiance = predire_nutriscore(request.app.state.modele_nutriscore, nutriments)
    return Score(
        code=code,
        predicted_grade=grade,
        confidence=confiance,
        nutriscore_grade=produit["nutriscore_grade"],
    )


@app.get("/produits/{code}/substituts", response_model=Substitutes, responses={**ERREUR_404, **ERREUR_501})
def lire_substituts(code: str = CODE, limit: int = Query(default=5, ge=1, le=20)):
    raise HTTPException(status_code=501, detail="Substituts pas encore disponibles")


@app.post("/assistant", response_model=AssistantAnswer, responses={**ERREUR_501, **ERREUR_503})
def demander_assistant(question: AssistantQuestion):
    raise HTTPException(status_code=501, detail="Assistant pas encore branché sur l'API")
