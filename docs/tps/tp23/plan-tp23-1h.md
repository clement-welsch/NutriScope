# Plan d'action · Terminer le TP 23 en 1 heure (périmètre autonome, sans TP 16)

**Branche de travail :** `Klement/feat/tp23-api` (fork personnel `origin`)  
**Objectif :** livrer une API FastAPI complète, testée, mesurée et documentée sur 3 routes actives (`GET /produits/{code}`, `GET /produits/{code}/score`, `POST /assistant`), en laissant `GET /produits/{code}/substituts` en `501` assumé en attendant le TP 16.

---

## État de départ (déjà en place)

- Schémas Pydantic complets dans `src/api/schemas.py` (`Product`, `Nutrients`, `Score`, `Substitutes`, `AssistantQuestion`, `AssistantAnswer`).
- Route `GET /produits/{code}/score` branchée dans `src/api/main.py` avec `models/model.joblib`, `src/ml/nutriscore.py`, `src/ml/pretraitement.py` et `lire_produit_par_code` dans `src/database/connection.py`.
- Tests unitaires mockés de `/score` et du prétraitement au vert (`tests/test_api_score.py`, `tests/test_pretraitement.py`).
- Socle assistant déjà prêt dans `src/assistant/` (`catalogue.py`, `assistant.py`, `client_ollama.py`, `garde_fous.py`, `outils.py`).

---

## Feuille de route chronométrée (60 min)

### 00 – 05 min · Préparation et nettoyage de `/score` (5 min)

- [ ] Supprimer les deux `print(...)` de debug dans `predire_nutriscore` (`src/ml/nutriscore.py`, lignes 55-56).
- [ ] Vérifier que PostgreSQL tourne (pour les tests réels de `/score` et `/produits/{code}`) et qu'Ollama est démarré avec le modèle retenu dans `docs/adr/0001-modele-et-mode-d-acces.md` (`qwen3:8b`).
- [ ] Vérifier la présence des Parquets dans `data/extracts/` (requis par `charger_catalogue()` pour l'assistant).

---

### 05 – 20 min · Implémenter `GET /produits/{code}` (15 min)

Choix recommandé pour rester cohérent avec `/score` et `sql/schema.sql` : lire directement dans PostgreSQL via `src/database/connection.py` (accès direct à `brands.name` et `categories.tag` sans recharger de colonnes supplémentaires en RAM).

- [ ] Dans `src/database/connection.py`, ajouter `lire_fiche_produit_par_code(code: str) -> dict | None` :
  - `SELECT` sur `products` (`code`, `name`, `completeness`, `nutriscore_grade`, `nutriscore_score`)
  - `LEFT JOIN brands` pour `brand`
  - `LEFT JOIN nutrients` pour `energy_kcal`, `proteins`, `carbohydrates`, `sugars`, `fat`, `saturated_fat`, `fiber`, `salt`
  - requête (ou agrégation) sur `products_categories` + `categories` pour récupérer la liste `categories` (`list[str]`, `[]` si aucune).
- [ ] Dans `src/api/main.py`, remplacer le `501` de `lire_produit` :
  - lever `HTTPException(status_code=404, detail=f"Produit {code} inconnu")` si absent ;
  - convertir les valeurs numériques non nulles en `float` (les `Decimal` PostgreSQL passent bien en Pydantic, mais garder explicitement `None` quand `NULL` — **jamais `0`**) ;
  - retourner `Product(..., nutrients=Nutrients(...))`.
- [ ] Retirer `ERREUR_501` du décorateur `@app.get("/produits/{code}", ...)` pour n'exposer que `200`, `404` et `422` dans Swagger.
- [ ] *(Optionnel si temps)* : encapsuler les erreurs de connexion PostgreSQL dans `/produits/{code}` et `/score` (ou documenter la dépendance PostgreSQL).

---

### 20 – 35 min · Implémenter `POST /assistant` (15 min)

- [ ] Dans `src/api/main.py` (`lifespan`) :
  - charger le catalogue une seule fois au démarrage : `app.state.catalogue = charger_catalogue()` ;
  - instancier le client LLM conforme à l'ADR 0001 : `app.state.client_ollama = ClientOllama(timeout=60)` (un timeout de 60 s évite de couper un appel CPU légitime mais protège la route HTTP).
- [ ] Dans `demander_assistant(request: Request, question: AssistantQuestion)` :
  - appeler `repondre(question.question, request.app.state.catalogue, request.app.state.client_ollama)` dans un bloc `try / except (ConnectionError, RuntimeError)` ;
  - en cas d'exception, lever `HTTPException(status_code=503, detail="Assistant indisponible : réessayez plus tard.")` ;
  - extraire `sources` depuis `resultat["appels"]` (codes des fiches renvoyées par `chercher_produit`, ex. `f"fiche produit {p['code']}"`) ;
  - retourner `AssistantAnswer(answer=resultat["reponse"], sources=sources, model=request.app.state.client_ollama.modele)`.
- [ ] Retirer `ERREUR_501` du décorateur `@app.post("/assistant", ...)` pour exposer `200`, `422` et `503`.
- [ ] Vérifier que `GET /produits/{code}/substituts` reste inchangé (`501`, `ERREUR_404`, `ERREUR_501`).

---

### 35 – 47 min · Compléter les tests automatisés (12 min)

- [ ] Mettre à jour `tests/test_api_score.py` : dans la fixture `modele`, mocker aussi `main.charger_catalogue` pour que `with TestClient(main.app)` n'essaie pas de lire `data/extracts/*.parquet` pendant les tests unitaires.
- [ ] Créer `tests/test_api.py` (avec `TestClient(main.app)` + `monkeypatch`) pour couvrir sans PostgreSQL ni Ollama :
  - `GET /produits/{code}` : produit complet (`200`), produit avec champs/nutriments `None` (`200`, valeurs absentes à `None`), produit inconnu (`404`), code invalide (`422`) ;
  - `POST /assistant` : scénario nominal avec un faux client à 2 tours (`200`, vérification de `answer`, `sources`, `model`), question vide ou > 500 caractères (`422`), client levant `ConnectionError` (`503`) ;
  - `GET /produits/{code}/substituts` : renvoie `501` ;
  - contrat Swagger (`/openapi.json`) : vérifier les codes de retour annoncés pour chaque route.
- [ ] Lancer les tests ciblés :

```powershell
uv run --locked pytest tests/test_api.py tests/test_api_score.py -q
```

---

### 47 – 55 min · Validation réelle et mesure de latence (8 min)

- [ ] Démarrer le serveur en local :

```powershell
uv run --locked uvicorn src.api.main:app --reload --reload-dir src
```

- [ ] Ouvrir `http://127.0.0.1:8000/docs` :
  - tester manuellement un code réel (ex. `3017620422003`) sur `/produits/{code}`, `/produits/{code}/score`, `/produits/{code}/substituts` (`501`) et une question sur `/assistant` ;
  - prendre une capture d'écran de Swagger et l'enregistrer sous `docs/images/swagger.png`.
- [ ] Écrire et exécuter `outils/mesurer_latence_api.py` (avec `httpx`, `timeout=None`) :
  - mesurer ~20–50 appels sur `GET /produits/{code}` et `GET /produits/{code}/score` ;
  - faire 1 appel de chauffe (non compté) puis 5 questions sur `POST /assistant` ;
  - calculer médiane, p95 et max (en ms) pour chaque route active.

---

### 55 – 60 min · Documentation et contrôle qualité final (5 min)

- [ ] Rédiger `docs/api.md` avec :
  - commande de lancement et prérequis (PostgreSQL, `data/extracts/`, `models/model.joblib`, Ollama `qwen3:8b`) ;
  - capture Swagger (`docs/images/swagger.png`) ;
  - contrat, exemples JSON et codes retour des 4 routes (en précisant que `/substituts` reste en `501` en attente du TP 16) ;
  - tableau des latences mesurées + analyse prod (pourquoi `/assistant` — et éventuellement la connexion BDD par requête sur `/score` — pose problème en prod, et les options : streaming, modèle plus léger/GPU/API hébergée, pool/cache).
- [ ] Vérifier lint, formatage et suite complète de tests :

```powershell
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked pytest -q
```

- [ ] Ajouter 3 lignes dans `docs/journal.md` (fait, problèmes/limites, suite TP 16 / TP 24).
- [ ] Committer sur `Klement/feat/tp23-api` et merger dans ton `develop` personnel (`origin/develop`).
