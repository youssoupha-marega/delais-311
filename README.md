# Délais du 311

**Nid-de-poule, déchets, arbre… Parmi 100 demandes semblables au 311 de Montréal, combien sont fermées après 3, 10, 30 ou 90 jours ?**

**[Ouvrir le site](https://delais-311-8f193274fb7d.herokuapp.com/)** · [Documentation](https://delais-311-8f193274fb7d.herokuapp.com/guide/) · [Essayer l'API](https://delais-311-8f193274fb7d.herokuapp.com/api/docs)

[![100 points, un par demande semblable](docs/images/delais.png)](https://delais-311-8f193274fb7d.herokuapp.com/)

La première ouverture peut prendre quelques secondes : le petit serveur se réveille.

> Projet indépendant, sans lien avec la Ville de Montréal. « Fermée » ne veut pas dire « réglée ».

## Le problème et la solution

- **Le problème :** Après un signalement au 311, on ne sait pas combien de temps attendre.
- **La solution :** Le site montre en combien de temps 100 demandes semblables ont été fermées, selon le type et l'arrondissement.
- **Le résultat :** Sur 100 demandes jamais vues, 68 ont été fermées en 10 jours. Le calcul en prévoyait 66.

## Ce qu'on peut vérifier

- **12 mois jamais vus.** Sur 100 demandes, le calcul en prévoyait 66 fermées en 10 jours. La réalité : 68.
- **L'arrondissement compte.** En tenir compte réduit l'erreur de 13 %, par rapport à la ville seule.
- **Les demandes encore ouvertes sont comptées.** Les oublier donnerait des délais trop courts.
- **Une idée refusée.** Tenir compte de la saison augmente l'erreur de 2 %.
- **Les règles** ont été [enregistrées avant le test](docs/protocole.md), modifications comprises.

**La moyenne cache des écarts.** Dans 9 arrondissements sur 19, le calcul se trompe de plus de 5 points pour au moins un délai, et jusqu'à 11 points à Outremont. C'est aussi le cas de 40 types de demandes sur 114. Le site le signale. [Toutes les limites](docs/resultats.md)

## Comment c'est fait

- **Données :** 1,76 million de demandes, contrôlées et regroupées en SQL avec DuckDB.
- **Calcul :** courbes de Kaplan-Meier, écrites avec NumPy et testées sur des exemples faits à la main.
- **API :** FastAPI et une base SQLite de 3 Mo.
- **Interface :** React et TypeScript.
- **Documentation :** MkDocs, servie avec le site.
- **Automatisation :** GitHub Actions pour les tests et la mise en ligne.

Pour l'installer, suivez [Relancer chez soi](docs/relancer.md).

## Données et licences

[Requêtes 311](https://donnees.montreal.ca/dataset/requete-311), Ville de Montréal, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr), regroupées et transformées. Les fichiers de `donnees/` et `resultats/` en sont tirés et suivent cette licence. Seul le code est sous licence [MIT](LICENSE).

Réalisé par [Youssoupha Marega](https://www.youssouphamarega.com).
