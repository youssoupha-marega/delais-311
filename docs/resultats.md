# Les résultats

Test ouvert une seule fois, sur 405 841 demandes déposées de septembre 2025 à août 2026. Les types trop rares (5 495 demandes) sont laissés de côté.

## Les trois méthodes

Le score de Brier mesure l'erreur. Plus il est petit, mieux c'est.

| Méthode | Erreur | Décision |
|---|---|---|
| A. La ville seule | 0,137 | référence |
| **B. Arrondissement et ville** | **0,119** | **retenue** |
| C. B avec la saison | 0,121 | refusée |

- **B contre A :** 13,2 % d'erreur en moins, intervalle à 95 % de 12,6 à 13,7 %. Mieux dans 27 arrondissements et villes sur 34, et dans les 19 qui ont 500 demandes ou plus.
- **C contre B :** 2,2 % d'erreur en plus. Garder seulement la même saison laisse moins de cas, ce qui l'explique peut-être.

## Peut-on croire les pourcentages ?

| Fermées en | Prévu | Réel |
|---|---|---|
| 3 jours | 41,2 % | 41,9 % |
| 10 jours | 66,3 % | 67,7 % |
| 30 jours | 81,9 % | 83,4 % |
| 90 jours | 91,9 % | 92,9 % |

La fourchette de 10 à 90 % devait contenir 80 % des durées. Elle en contient 80,1 %, si un jour à cheval sur une borne compte en partie. Lue en jours entiers, comme sur le site, elle en contient 90 % : elle est donc un peu large. Avec cette lecture, le seuil de 87 % aurait été dépassé. [Pourquoi la mesure a été précisée](protocole.md#modifications)

## Les limites

- **Certains arrondissements sont moins bien prévus.** L'écart dépasse 5 points pour au moins un délai dans 9 arrondissements sur 19. Il atteint 11 points à Outremont, 10 à L'Île-Bizard – Sainte-Geneviève, et 9 à Anjou et à Mercier – Hochelaga-Maisonneuve. Le site prévient quand on les choisit.
- **Certains types aussi.** L'écart dépasse 5 points pour 40 types sur les 114 qui ont 500 demandes ou plus, et 10 points pour 7 d'entre eux. Le pire : la distribution de bacs au comptoir, avec 34 points. Le site prévient aussi.
- **Le calcul est un peu prudent.** Il prévoit chaque fois un peu moins de fermetures que la réalité.
- **Une demande précise reste difficile à prévoir.** Sur les 480 demandes du jeu, la tranche la plus probable est la bonne 242 fois, soit 50 %. Le jeu écarte les cas trop rares, ce qui aide un peu le calcul. C'est pourquoi le site montre 100 points, et non une date.
- **Le passé peut changer.** Un nouveau contrat ou une grève changerait les délais.
- **Les données s'arrêtent au 28 décembre 2026.** Le site ne se met pas à jour seul.
- **Ce n'est pas un classement.** Les demandes et les façons de les fermer diffèrent d'un arrondissement à l'autre.
