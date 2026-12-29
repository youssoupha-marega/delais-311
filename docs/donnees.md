# Les données

**Source :** [Requêtes 311](https://donnees.montreal.ca/dataset/requete-311), Ville de Montréal, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr).

- 1 759 613 demandes de service, du 1er janvier 2022 au 28 décembre 2026.
- Les simples demandes d'information, les commentaires et les plaintes ne sont pas utilisés.
- Colonnes lues : type, arrondissement, date de dépôt, moyen de contact, dernier statut et sa date. Aucune adresse.

La lecture passe par l'API publique de la Ville, une page à la fois, avec une pause entre les pages.

## Les contrôles

Le calcul s'arrête si un contrôle échoue. Résultats dans `resultats/qualite.json`.

| Contrôle | Résultat |
|---|---|
| Lignes reçues et annoncées | 1 759 613 et 1 759 613 |
| Lignes répétées | 0 |
| Fichier changé pendant la lecture | non |
| Dates illisibles ou à l'envers | 0 |
| Demandes sans arrondissement | 7 |
| Fermetures en lot (20 ou plus à la même minute) | 3,2 % |

Le contrôle des statuts a servi : il a trouvé « Réactivée », absent du protocole. [Voir la modification](protocole.md#modifications)

## Ce que les données ne disent pas

- **Le résultat sur le terrain.** On connaît la date de fermeture, pas celle des travaux.
- **L'historique.** Seul le dernier statut est publié. Une demande rouverte puis refermée paraît plus longue.
- **Les corrections.** Le type ou l'arrondissement a pu être corrigé après le dépôt.
- **La cause d'un délai.**

## La vie privée

Le fichier de la Ville contient des rues. Une date et une durée exactes suffiraient à y retrouver une demande. Le jeu donne donc seulement le mois et la tranche du délai, pour des demandes sur l'espace public. Il y a toujours au moins 5 demandes identiques.
