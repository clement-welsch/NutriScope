# TP 24 — Application de démonstration avec Streamlit

**Séance prévue :** mercredi 9 décembre 2026  
**Objectif :** réaliser une interface de démonstration NutriScope qui consomme l’API du projet.

> Ce document prépare la réalisation du TP. Il décrit le travail attendu et les points à valider ; il ne signifie pas que l’application ou les routes API sont déjà opérationnelles.

## 1. Contexte et objectif

Le TP24 transforme les fonctionnalités exposées par l’API en un parcours utilisable par une personne extérieure à l’équipe. Le cahier des charges propose Streamlit pour développer rapidement cette application.

À la fin de la séance, un utilisateur doit pouvoir rechercher un produit, consulter sa fiche et l’explication de son score, accéder aux alternatives disponibles et poser une question à l’assistant. L’interface échange uniquement avec l’API HTTP : elle ne se connecte ni à PostgreSQL, ni aux fichiers Parquet, ni directement aux modèles.

## 2. État de départ et prérequis

### Éléments constatés dans le dépôt au 8 décembre 2026

- La configuration `pyproject.toml` fixe Python 3.12 et utilise `uv` pour gérer les dépendances.
- Le cahier des TP prévoit quatre routes API pour le TP23 : fiche produit, score, substituts et assistant.
- Le plan de travail du TP23 indique que la route substituts doit rester en `501` tant que le TP16 n’est pas intégré.
- Dans la copie du dépôt examinée pour préparer ce document, `src/api/` ne contient pas encore les fichiers source de l’API. Il faut donc vérifier la branche et le résultat du TP23 avant de brancher l’interface.
- Le contrat listé pour le TP23 recherche un produit par code-barres. Le TP24 demande une recherche par nom **ou** code-barres : la recherche par nom nécessite une route de recherche dans l’API, ou une décision explicite de réduire le parcours à la recherche par code.

### Vérifications à faire avant de développer l’interface

1. Se placer sur la branche contenant l’API finalisée et vérifier que son démarrage et ses tests fonctionnent.
2. Consulter la documentation Swagger de l’API (`/docs`) et relever les chemins, paramètres, formats JSON et codes HTTP réellement disponibles.
3. Vérifier quels services sont requis par les routes utilisées (base PostgreSQL, modèle, Ollama ou autres).
4. Décider avec l’équipe comment traiter la recherche par nom si aucune route ne la prend en charge.
5. Ne pas masquer les fonctions indisponibles : si la route substituts renvoie encore `501`, l’application doit l’indiquer clairement.

## 3. Choix de technologie — ADR courte

### Décision proposée

Utiliser Streamlit pour l’interface de démonstration. La décision privilégie une réalisation rapide en Python, cohérente avec le dépôt et suffisante pour présenter les parcours métier sans développer un front-end séparé. L’application Streamlit reste un client de l’API : les règles métier, les accès aux données et les appels aux modèles restent côté API.

### Conséquences

Cette solution permet de produire rapidement un formulaire de recherche, une fiche produit, des indicateurs de score et un espace de dialogue. Elle convient à une démonstration et à la validation des parcours. Elle lie toutefois l’interface à l’écosystème Python et ne constitue pas, à elle seule, une interface de production durcie. Les dépendances de l’interface devront être déclarées dans la configuration du projet et l’URL de l’API devra être configurable, sans adresse locale codée en dur.

## 4. Parcours utilisateur à couvrir

### Parcours A — Rechercher un produit

1. L’utilisateur saisit un code-barres ou, si l’API le permet, un nom de produit.
2. Il lance la recherche avec un bouton explicite.
3. L’application affiche un indicateur pendant l’appel réseau.
4. En cas de succès, elle ouvre la fiche correspondante.
5. Si le produit est introuvable, elle affiche un message compréhensible et propose de vérifier la saisie.

Ne pas simuler une recherche par nom côté interface en chargeant la base ou les Parquets. Si cette fonction est demandée, faire évoluer le contrat API et documenter ce changement.

### Parcours B — Consulter la fiche et le score

Afficher seulement les informations renvoyées par l’API, par exemple le nom, la marque, le code, les catégories, les nutriments disponibles et le Nutri-Score fourni ou prédit. Pour un score prédit, afficher explicitement qu’il s’agit d’une prédiction du modèle ; ne pas le présenter comme le score fourni par Open Food Facts.

Une donnée absente reste absente : ne pas la remplacer par zéro. L’explication du score doit provenir de l’API ou d’une règle documentée ; ne pas inventer d’explication nutritionnelle dans l’interface.

### Parcours C — Consulter les alternatives

Afficher les produits retournés par l’API avec les critères de comparaison que le contrat permet réellement d’expliquer. Si la route est indisponible (`501`) ou ne retourne aucun résultat, distinguer ces deux situations et ne pas fabriquer de recommandations.

### Parcours D — Dialoguer avec l’assistant

1. L’utilisateur écrit une question dans une zone de saisie.
2. L’application envoie la question à l’API.
3. Un état de chargement reste visible pendant la réponse.
4. La réponse est affichée avec les sources renvoyées par l’API, si disponibles.
5. En cas de délai dépassé ou d’assistant indisponible, afficher un message et permettre une nouvelle tentative.

Présenter l’assistant comme un outil d’information générale, pas comme un service de conseil médical personnalisé.

## 5. Contrat d’intégration à vérifier

Les chemins ci-dessous reprennent le cahier des TP. Ils sont à confirmer dans Swagger avant utilisation.

| Besoin de l’interface | Contrat prévu | Point de vigilance |
|---|---|---|
| Lire la fiche produit | `GET /produits/{code}` | Le code doit être validé ; produit inconnu attendu en erreur contrôlée. |
| Lire le score | `GET /produits/{code}/score` | Distinguer score source et prédiction ; afficher les valeurs absentes comme telles. |
| Lire les alternatives | `GET /produits/{code}/substituts` | Le plan TP23 prévoit provisoirement `501` tant que la brique de substitution n’est pas intégrée. |
| Poser une question | `POST /assistant` | Vérifier le format JSON, la limite de longueur, le délai réseau et la présence éventuelle de sources. |
| Rechercher par nom | À définir | Non listé dans le contrat TP23 décrit dans le cahier. Ajouter une route API si cette recherche reste dans le périmètre. |

L’application doit utiliser un client HTTP centralisé. Chaque fonction de l’interface appelle ce client, qui construit les requêtes vers l’URL de base configurée, applique des délais d’attente raisonnables, vérifie les codes HTTP et transforme les erreurs réseau en erreurs affichables.

## 6. Organisation de fichiers proposée

À adapter à la structure réellement retenue dans le dépôt :

```text
app.py                         # Point d’entrée Streamlit et composition des écrans
src/interface/api_client.py   # Appels HTTP vers l’API NutriScope
docs/adr/0002-interface-streamlit.md  # Décision d’architecture courte
docs/tps/tp24/                 # Présent guide et guide utilisateur final
```

Ne pas placer les requêtes SQL, la logique de calcul du score ou les appels au modèle dans `app.py` ou dans le client Streamlit. Le client HTTP ne fait que communiquer avec l’API et rendre ses réponses disponibles à l’interface.

## 7. États d’interface et erreurs

Prévoir au minimum les états suivants :

| Situation | Comportement attendu |
|---|---|
| Appel en cours | Indicateur de chargement visible ; désactiver ou éviter les doubles soumissions si nécessaire. |
| Résultat reçu | Afficher les données réellement présentes dans la réponse API. |
| Produit absent (`404`) | Message indiquant que le produit n’a pas été trouvé. |
| Saisie invalide (`422`) | Demander une correction de la saisie sans exposer une trace technique. |
| Fonction non disponible (`501`) | Expliquer que la fonction n’est pas encore intégrée. |
| API inaccessible (`5xx`, connexion refusée) | Message d’indisponibilité et indication de réessayer plus tard. |
| Assistant lent | Afficher l’attente ; en cas de timeout, proposer une nouvelle tentative sans perdre la question. |
| Réponse partielle ou donnée manquante | Afficher ce qui est connu et signaler les champs indisponibles. |

Les messages destinés à l’utilisateur ne doivent pas afficher de secrets, de traces Python ou de détails internes de la base.

## 8. Plan de réalisation

1. **Valider le prérequis API** : branche, démarrage, routes, Swagger et services requis.
2. **Trancher le contrat de recherche** : nom et code-barres, ou code-barres seulement si l’équipe réduit explicitement le périmètre.
3. **Déclarer les dépendances** Streamlit et le client HTTP dans la configuration du projet, en respectant le flux `uv` et le verrouillage des versions.
4. **Créer le client API** et vérifier chaque route avec une réponse réelle ou un mock de test ; centraliser les erreurs et les délais d’attente.
5. **Construire le parcours fiche produit** : recherche, fiche, nutriments disponibles et score avec sa nature clairement indiquée.
6. **Ajouter alternatives et assistant**, en traitant explicitement les erreurs et routes non disponibles.
7. **Tester le parcours complet** avec les services nécessaires, puis demander à une personne extérieure à l’équipe de l’exécuter sans aide.
8. **Rédiger le guide utilisateur d’une page**, noter les limites connues et préparer le commit.

## 9. Vérification et démonstration

### Scénarios de vérification manuelle

- Recherche d’un produit connu par son code-barres.
- Recherche par nom, uniquement si le contrat API la prend en charge.
- Produit inconnu et saisie invalide.
- Produit dont certains nutriments sont absents.
- Score source et score prédit, si les deux existent.
- Route de substitution disponible, vide ou encore en `501`.
- Question valide à l’assistant, puis assistant indisponible ou trop lent.
- API arrêtée : l’application reste lisible et explique l’indisponibilité.
- Parcours complet réalisé par une personne extérieure sans consigne orale.

### Critères d’acceptation

- L’application démarre à partir des instructions du dépôt.
- Les parcours retenus fonctionnent de bout en bout avec l’API.
- Le code de l’application ne se connecte pas directement à la base et n’appelle pas les modèles.
- Les états de chargement, d’absence de produit et d’indisponibilité sont visibles et compréhensibles.
- Aucune valeur nutritionnelle absente n’est transformée en zéro ; aucune recommandation ou explication n’est inventée.
- Une personne extérieure peut réaliser le parcours de démonstration sans aide.
- Un guide utilisateur d’une page et une note de décision Streamlit sont versionnés.

### Livrables attendus

- Application de démonstration fonctionnelle.
- ADR courte justifiant le choix de Streamlit.
- Guide utilisateur d’une page avec démarrage, parcours et limites connues.
- Résultat des vérifications réellement exécutées et commit fonctionnel.

## 10. Notes pour le journal de projet

Après la séance, consigner dans `docs/journal.md` uniquement les faits constatés :

- **Fait :** parcours terminés et commandes réellement exécutées.
- **Décidé :** choix du contrat de recherche et état des routes indisponibles.
- **Bloqué / suite :** erreurs restantes, dépendances aux services, corrections à faire avant le TP25.

Ne pas inscrire comme « tests réussis » les scénarios qui n’ont pas été exécutés.
