# Protocole de test

Écrit avant de calculer le moindre délai. Seuls les statuts, les dates et les volumes ont été regardés.

## La question

Une personne dépose une demande au 311 de Montréal. Parmi 100 demandes semblables, combien sont fermées après 3, 10, 30 et 90 jours ?

## Les définitions

- **Fermée :** dernier statut Terminée, Refusée, Annulée ou Supprimée. La part de chaque motif est affichée. Aucun motif n'est exclu, car on ne le connaît qu'après.
- **Ouverte :** Acceptée, Prise en charge, Transmise pour traitement ou Urgente.
- **Durée :** du dépôt au dernier statut, en jours de 24 heures. Une demande ouverte a une durée coupée à la date la plus récente du fichier.
- **Lot :** 20 fermetures ou plus du même type, dans le même arrondissement et la même minute. Gardées et signalées.

Une demande rouverte puis refermée paraît plus longue : seule la dernière date est publiée.

## Le calcul s'arrête si

- le nombre de lignes diffère du total annoncé, une ligne est répétée, ou le fichier a changé pendant le téléchargement ;
- un statut est inconnu ;
- plus de 0,1 % des dates sont illisibles, ou la fin précède le dépôt ;
- plus de 1 % des types ou des arrondissements sont vides ;
- les lots dépassent 10 % des fermetures ;
- un mois a moins de la moitié des demandes habituelles pour ce mois de l'année.

## Les méthodes

Toutes apprennent sur les 24 derniers mois.

- **A, la référence :** courbe de Kaplan-Meier de la ville, par type de demande.
- **B :** (n × courbe de l'arrondissement + k × courbe A) / (n + k). Avec peu de cas, on se rapproche de la ville. k est choisi parmi 10, 30, 100 et 300.
- **C :** comme B, avec les seules demandes déposées à 45 jours près du même moment de l'année.

Moins de 100 cas en ville : « pas assez de cas ».

## La validation

Chaque premier du mois, on apprend sur le passé, puis on prévoit les demandes du mois. Une demande fermée après cette date est vue comme encore ouverte.

- **Réglage :** demandes de septembre 2024 à mai 2025.
- **Test, ouvert une seule fois :** demandes de septembre 2025 à août 2026, toutes suivies au moins 90 jours.

## La décision

Mesure : score de Brier moyen à 3, 10, 30 et 90 jours.

- B remplace A s'il fait au moins 5 % de mieux, avec un intervalle à 95 % qui exclut zéro (blocs d'une semaine), et un gain dans au moins deux tiers des arrondissements.
- C remplace B avec les mêmes seuils.
- **Calibration :** écart moyen d'au plus 5 points à chaque délai. La fourchette de 10 à 90 % doit contenir 75 à 87 % des durées.
- Si la calibration échoue, le site montre le passé, sans prévision.

## Ce qu'on n'a pas le droit de dire

« Réglée », « réparée », « tel arrondissement travaille mieux », « votre demande sera fermée le… », ni la cause d'un délai. On dit : « parmi 100 demandes semblables ».

## Modifications

- **29 décembre 2026, avant tout calcul de délai :** le contrôle des statuts a arrêté le calcul. Le statut « Réactivée » (74 demandes sur 1 759 613) manquait à la liste. Il est compté comme ouvert.
- **29 décembre 2026, après le réglage et avant l'ouverture du test :** le protocole ne disait pas comment compter la fourchette avec des jours entiers. Le premier calcul comptait un jour entier dès qu'il touchait une borne, et donnait 90 % même pour une bonne méthode. Un jour à cheval compte maintenant pour sa partie dedans. Le seuil de 75 à 87 % ne change pas.
