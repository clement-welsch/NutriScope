# TP23 · Brancher la route de prédiction du Nutri-Score

L'exercice part de `lire_score` dans `src/api/main.py`. Le modèle reçoit les nutriments pour 100 g et prédit un grade. La route assemble la réponse HTTP, qui comprend aussi le grade déjà enregistré en base. Lis d'abord `Score` dans `src/api/schemas.py` et compare les champs `predicted_grade` et `nutriscore_grade`.

## TODO 1 · Faire fonctionner la route avec un produit fictif

1. Pars d'un code texte de 13 chiffres commençant par zéro. Le code identifie le produit et doit conserver son zéro initial. Prépare une ligne fictive avec des noms de nutriments SQL. Tu peux reprendre les clés de `COLONNES_BDD_VERS_MODELE` dans `src/ml/pretraitement.py`.
2. Fais fonctionner `lire_score` avec cette ligne en mémoire. Utilise `charger_modele` et `predire_nutriscore` dans `src/ml/nutriscore.py`. Repère le type de leur entrée et la valeur de retour de chacune avant de les appeler. L'artefact du dépôt se trouve dans `models/model.joblib`.
3. Prends un grade enregistré fictif différent de la prédiction pour vérifier que chaque valeur arrive dans le bon champ. Essaie aussi un grade enregistré absent, représenté par `None` en Python.

**Indice 1.** Tu disposes déjà du code dans le paramètre de la route. La prédiction produit deux valeurs et le schéma `Score` attend quatre champs.

**Indice 2.** Pour tester sans entraîner un modèle ou remplir une base, lance le serveur avec `uv run --locked uvicorn src.api.main:app` et utilise la route dans Swagger à l'adresse `http://127.0.0.1:8000/docs`. Vérifie que le code est restitué à l'identique, que le grade prédit appartient à `a`–`e` et que la confiance est un nombre entre 0 et 1.

**Validation.** La réponse HTTP est 200 pour ton produit fictif, et un code contenant une lettre renvoie toujours 422. Retire les valeurs fictives de la route à l'étape suivante.

## TODO 2 · Relier la recherche du produit à la prédiction

1. Cherche d'abord si la branche d'intégration fournit déjà une fonction de lecture par code. À défaut, lis `sql/schema.sql`, puis écris une fonction de lecture que tu pourras tester indépendamment de FastAPI. Les tables `products` et `nutrients` partagent la colonne `code`. Le grade enregistré se trouve dans `products`. Vérifie la disponibilité du pilote PostgreSQL avant de choisir comment ouvrir la connexion.
2. Distingue un code inconnu d'une ligne de nutriments qui contient un `NULL` ou un zéro. Pour décider du comportement lorsqu'un produit existe sans ligne de nutriments, demande-toi si ton choix de jointure permet de voir ce cas. Note la décision retenue dans ton test.
3. Dans la route, traite le produit inconnu avant d'appeler la prédiction. Repère dans `main.py` la différence entre les réponses documentées dans le décorateur et les exceptions levées à l'exécution.

**Indice SQL.** Si tu utilises `sqlalchemy.text`, cherche comment transmettre un paramètre nommé `:code` séparément du texte de la requête. Vérifie que tu peux récupérer des colonnes par leur nom. Les noms de colonnes qui arrivent à `predire_nutriscore` doivent correspondre aux clés SQL du prétraitement.

**Validation.** Un produit connu reçoit son propre grade enregistré, un code valide mais inconnu renvoie 404 et une valeur SQL nulle reste manquante jusqu'au prétraitement. Fais les premiers essais sur des données de test.

## TODO 3 · Réutiliser le modèle et compléter les tests

1. Choisis où charger l'artefact pour le réutiliser sur plusieurs requêtes dans un même processus. Vérifie séparément le chemin utilisé et le moment du chargement. Observer deux requêtes successives avec un point d'arrêt dans `charger_modele` te permet de vérifier ta décision.
2. Dans `tests/test_api_score.py`, conserve les cas 422 déjà écrits. Ajoute un cas nominal qui contrôle les quatre champs et un cas 404. Pour rendre ces tests reproductibles, remplace la recherche en base et la prédiction par des fonctions de test aux résultats fixes.
3. Vérifie le contrat Swagger après l'implémentation. La route doit annoncer les statuts qu'elle peut réellement renvoyer. Garde une validation séparée sur l'artefact réel et la base de test pour contrôler le branchement complet.

**Indice pytest.** Si tes accès passent par `Depends`, regarde `app.dependency_overrides`. Si la route appelle des fonctions du module, essaie la fixture `monkeypatch` sur les noms tels qu'ils sont utilisés dans ce module. Pour le test 404, un double de prédiction qui échoue s'il est appelé permet de vérifier que la route s'arrête au bon endroit.

**Commande ciblée.** `uv run --locked pytest tests/test_api_score.py -q`
