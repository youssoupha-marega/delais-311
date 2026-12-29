# Délais du 311

**Parmi 100 demandes semblables au 311 de Montréal, combien sont fermées après 3, 10, 30 ou 90 jours ?**

[Ouvrir le site](/){ .md-button .md-button--primary } [Essayer l'API](/api/docs){ .md-button }

## Le projet en une minute

1. Le 311 reçoit environ 350 000 demandes par an. La Ville publie la date et le statut de chacune.
2. Beaucoup sont encore ouvertes. Les oublier donnerait des délais trop courts.
3. Le calcul les compte correctement, puis mélange les délais de l'arrondissement et ceux de la ville.
4. Il a été vérifié sur 12 mois qu'il n'avait jamais vus.

| Sur 100 demandes, fermées en | Prévu | Réel |
|---|---|---|
| 3 jours | 41 | 42 |
| 10 jours | 66 | 68 |
| 30 jours | 82 | 83 |
| 90 jours | 92 | 93 |

Cette moyenne cache des écarts plus grands dans certains arrondissements. [Voir les limites](resultats.md)

!!! note "À savoir"
    « Fermée » ne veut pas dire « réglée ». Projet indépendant, sans lien avec la Ville de Montréal.

## Le chemin des données

```mermaid
flowchart LR
  A[API de la Ville<br>1,76 million de demandes] --> B[Contrôles de qualité]
  B --> C[Courbes en SQL<br>DuckDB]
  C --> D[Test sur 12 mois]
  C --> E[Petite base<br>SQLite, 3 Mo]
  E --> F[API FastAPI]
  D --> F
  F --> G[Site React]
```
