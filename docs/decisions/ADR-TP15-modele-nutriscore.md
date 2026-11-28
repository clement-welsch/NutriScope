# ADR TP15 — Modèle de prédiction du grade Nutri-Score

## Contexte

Le TP15 compare des pipelines qui prédisent le grade déclaré dans Open Food Facts. La prédiction et le grade déclaré ont une provenance distincte du calcul officiel selon le barème applicable. Le [notebook TP15](../../notebooks/ml_nutriscore_tp15.ipynb) reprend les variables, le split figé et les cinq plis du [TP14](../../notebooks/ml_nutriscore.ipynb). Le score numérique est exclu des entrées.

## Options

| Option | Performance et latence TP15 | Maintenance à examiner |
| --- | --- | --- |
| Régression logistique | À mesurer | Modèle linéaire et peu de réglages |
| Forêt aléatoire, brute ou équilibrée | À mesurer | Suivi de la pondération, de la taille de la forêt et du coût de réentraînement |
| Gradient boosting histogramme | À mesurer | Même bibliothèque et même préparation. Documenter le réglage retenu et le coût de réentraînement |

La forêt équilibrée est la référence historique du TP14, qui rapporte un F1 macro CV de 0,85860. Cet historique sert au contrôle de reproduction du protocole.

## Critères

Comparer le F1 macro sur les mêmes plis et les écarts par pli, avec l’accuracy et l’accuracy équilibrée en complément. Mesurer la latence du pipeline complet en appels unitaires et en lot sur le train, sur la même machine. Arbitrer selon le gain observé, son ampleur face à la dispersion entre plis, le coût de réentraînement et la simplicité de maintenance. Les contraintes de latence de l’application restent à préciser.

## Décision

**En attente.** Consigner ici le modèle, sa configuration et l’arbitrage après les mesures sur le train, avant d’ouvrir le test au TP15. Reporter ensuite les métriques de test du modèle figé dans le notebook.

## Conséquences et révision

Après validation, conserver un pipeline unique avec sa version, ses colonnes d’entrée et l’empreinte des données. Indiquer la provenance de la lettre affichée et appliquer les règles de prudence convenues dans la [note de limites](../ml/limites_nutriscore.md). Réexaminer la décision si le barème, la couverture par rayon, les erreurs graves ou les contraintes de latence évoluent. Toute modification motivée par l’audit du test demandera une nouvelle évaluation indépendante.
