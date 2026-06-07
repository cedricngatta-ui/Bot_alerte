# Chapitre 9 : Étude de cas et validation empirique

## 9.1. Scénarios d’évaluation
Pour valider notre solution, nous avons simulé trois scénarios critiques rencontrés fréquemment chez OPEN :
1.  **Demande de statut de réparation :** Le système doit fournir l'information instantanément sans intervention humaine.
2.  **Panne majeure sur une gamme de produits :** Le système doit identifier la récurrence et alerter automatiquement les responsables qualité.
3.  **Client mécontent suite à un retard :** Le système doit détecter la tonalité négative (Sentiment Analysis) et prioriser le ticket pour une gestion par un agent senior.

## 9.2. Résultats attendus et risques
Les tests préliminaires sur prototype suggèrent :
-   Une réduction de **40%** des appels entrants pour des demandes d'information simples.
-   Un gain de productivité de **25%** pour les agents grâce à la pré-qualification des dossiers.

### Risques identifiés :
-   **Risque technique :** Indisponibilité de l'API du CRM historique.
-   **Risque d'adoption :** Clients préférant le contact humain traditionnel. Pour mitiger cela, l'option de parler à un conseiller restera toujours accessible en dernier recours.
-   **Risque de données :** Erreurs dans la base de connaissances induisant le client en erreur. Une validation humaine systématique des nouveaux articles de la base sera mise en place.
