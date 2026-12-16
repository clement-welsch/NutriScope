# Revue DesignerUIX de la démo NutriScope

Cette fiche concerne le fork de Clément. Elle ne modifie ni les conventions de l’équipe, ni le code de l’API ; toute évolution partagée doit être revue avec Sacha.

## Avant une PR d’interface

Utiliser **UI Designer** pour les états et **UX Auditor** pour une entrée directe sur la page produit ou une erreur. Montrer dans cet ordre : produit identifié, Nutri-Score enregistré s’il existe, score prédit (clairement étiqueté), et limite ou action suivante. La confiance affichée ne garantit pas que le score est correct. Distinguer chargement, code inconnu, score non disponible et API indisponible : chaque message doit dire quoi faire ensuite sans effacer inutilement la saisie. Dans une vue RAG, séparer réponse, sources et absence de preuve.

## Recette minimale avant la soutenance

Essayer une maquette, puis la démo : un produit connu, un code inconnu et une API arrêtée. À froid, demander à un lecteur d’identifier en une minute le score enregistré, la prédiction et sa limite, puis de retrouver où corriger le code-barres ou réessayer selon l’état. Le seuil est une cible, pas un résultat déjà mesuré. Noter le premier clic et les erreurs d’interprétation ; joindre des captures anonymisées et le scénario effectivement testé. Ne pas déclencher pour une modification purement ETL ou ML sans effet annoncé sur l’affichage.

## Sources d’inspiration

[Microinteractions](https://github.com/wondelai/skills/blob/main/microinteractions/SKILL.md) · [Test d’orientation de Krug](https://github.com/wondelai/skills/blob/main/ux-heuristics/SKILL.md) · [Lean UX](https://github.com/wondelai/skills/blob/main/lean-ux/SKILL.md). Méthodes adaptées au projet ; aucune installation ni dépendance externe.
