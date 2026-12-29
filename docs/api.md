# Utiliser l'API

Gratuite, sans clé, en lecture seule. [Page d'essai](/api/docs)

| Adresse | Réponse |
|---|---|
| `GET /api/choix` | Types de demandes et arrondissements |
| `GET /api/delai?type=…&arrondissement=…` | Part fermée après 0 à 90 jours, nombre de cas, motifs |
| `GET /api/deviner` | Une vraie demande du test, au hasard |
| `GET /api/evaluation` | Tous les résultats du test |
| `GET /api/qualite` | Les contrôles de qualité |
| `GET /api/sante` | État du service |

## Exemple

```python
import httpx

r = httpx.get(
    "https://delais-311-8f193274fb7d.herokuapp.com/api/delai",
    params={"type": "Nid-de-poule", "arrondissement": "Verdun"},
    timeout=30,
)
courbe = r.json()["courbe"]
print(f"{courbe[10]:.0%} fermées en 10 jours")
```

Un type qui a moins de 100 cas en ville renvoie une erreur 404 : « Pas assez de cas ».
