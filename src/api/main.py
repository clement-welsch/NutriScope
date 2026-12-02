"""API NutriScope (TP 23).

Pour l'instant, les 4 routes renvoient 501 : seul le contrat est fixé.
Chaque binôme remplace le `raise HTTPException(501, ...)` de ses routes par le vrai code.

Lancer : uvicorn src.api.main:app --reload   puis ouvrir http://127.0.0.1:8000/docs
"""

import sys
from pathlib import Path

from src.ml.nutriscore import charger_modele, predire_nutriscore

ROOT = Path(__file__).resolve().parents[2]
if not __package__ and str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, HTTPException, Path, Query

from src.api.schemas import AssistantAnswer, AssistantQuestion, Product, Score, Substitutes

app = FastAPI(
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


@app.get("/produits/{code}/score", response_model=Score, responses={**ERREUR_404})
def lire_score(code: str = CODE):
    # 1. Construire un dictionnaire de nutriments fictifs.
    nutriments_test = {
        "energy_kcal": 361,
        "fat": 12.5,
        "saturated_fat": 4.2,
        "carbohydrates": 55,
        "sugars": 10,
        "proteins": 8,
        "salt": 1.2,
        "fiber": 0.0,
    }
    nutriscore_grade_test = "c"
    chemin = ROOT / "models" / "model.joblib"

    # 2. Charger le pipeline ML.
    modele = charger_modele(chemin)
    # 3. Prédire le Nutri-Score.
    grade, confiance = predire_nutriscore(modele, nutriments_test)

    # 4. Construire et retourner un objet Score.
    return Score(code=code, predicted_grade=grade, confidence=confiance, nutriscore_grade=nutriscore_grade_test)


@app.get("/produits/{code}/substituts", response_model=Substitutes, responses={**ERREUR_404, **ERREUR_501})
def lire_substituts(code: str = CODE, limit: int = Query(default=5, ge=1, le=20)):
    raise HTTPException(status_code=501, detail="Substituts pas encore disponibles")


@app.post("/assistant", response_model=AssistantAnswer, responses={**ERREUR_501, **ERREUR_503})
def demander_assistant(question: AssistantQuestion):
    raise HTTPException(status_code=501, detail="Assistant pas encore branché sur l'API")
