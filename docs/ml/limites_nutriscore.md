# Nutri-Score prédit — Limites et cas de prudence

## Ce que le modèle sait faire

**Faits observés.** La cible est le grade A–E déclaré dans Open Food Facts. Le TP14 rapporte, pour sa forêt équilibrée, un F1 macro test de 0,85775, une accuracy de 87,36 % et une accuracy équilibrée de 85,87 %. Ces chiffres concernent l’échantillon étiqueté du TP14. Le grade déclaré, le grade prédit et le calcul officiel selon le barème applicable ont des provenances distinctes.

**Incertitude.** Les produits dépourvus d’un grade déclaré peuvent différer des produits évalués, notamment par la complétude des fiches.

**À mesurer au TP15.** F1 macro, accuracy, accuracy équilibrée et parts d’erreurs à un cran, deux crans et trois crans ou plus.

## Classes difficiles

**Fait observé au TP14.** Dans la matrice de validation croisée de la forêt équilibrée, le rappel du grade B est d’environ 75 %. Environ 14 % des B sont prédits C et 10 % sont prédits A.

**À mesurer au TP15.** Relever les rappels, les principaux couples déclaré–prédit et leur gravité. Examiner jusqu’à cinq confusions voisines B/C ou D/E à partir des fiches du test. Pour chacune, documenter les preuves et les vérifications restantes avant d’attribuer une cause. Une faible marge du modèle désigne un cas à examiner.

## Couverture et biais possibles par rayon

**Incertitudes.** Les rayons peu représentés, les fiches incomplètes et les produits soumis à des règles de catégorie particulières peuvent concentrer des erreurs. La performance dépend aussi de la composition en grades du rayon. Aucun biais TP15 n’a encore été mesuré.

**À mesurer.** Comparer les effectifs train et test, la distribution des grades, le F1 macro, l’accuracy et les erreurs de deux crans ou plus par rayon `pnns_groups_1`. Identifier les rayons absents ou trop peu représentés pour conclure, en précisant les effectifs. Comparer la complétude des produits avec et sans grade déclaré avant de généraliser les résultats au catalogue.

## Cas de prudence pour l’application

**Règles proposées à valider.** Suspendre l’affichage d’une estimation si des nutriments essentiels manquent ou ont des unités incohérentes, si le rayon est inconnu ou insuffisamment évalué, ou si une règle propre au produit dépend d’une information absente. En cas de conflit avec le grade déclaré, conserver les deux provenances et orienter la fiche vers une vérification. Si une estimation est affichée, l’identifier comme « grade prédit ». Définir les critères d’abstention sur des données de validation et en mesurer la couverture avant intégration.

[Notebook TP15](../../notebooks/ml_nutriscore_tp15.ipynb) · [Notebook TP14](../../notebooks/ml_nutriscore.ipynb) · [ADR](../decisions/ADR-TP15-modele-nutriscore.md)

Données © Open Food Facts contributors, licence ODbL 1.0.
