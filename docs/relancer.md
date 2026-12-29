# Relancer chez soi

## Le site seulement

```bash
git clone https://github.com/youssoupha-marega/delais-311.git
cd delais-311
docker build -t delais-311 .
docker run -p 8000:8000 delais-311
```

Ouvrez <http://localhost:8000>.

## Tout recalculer

Il faut Python 3.12 et `curl`. La lecture prend environ 6 minutes, le reste moins de 2 minutes.

```bash
pip install -r requirements-dev.txt
sh delais/telecharger.sh
```

Écrivez ensuite `donnees/brut/source.json`. `total` est le nombre de lignes annoncé par l'API. `avant` et `apres` sont les dates `last_modified` du fichier, avant et après la lecture :

```json
{"total": 1759613, "avant": "2026-12-29T12:05:49", "apres": "2026-12-29T12:05:49"}
```

```bash
python -m delais.preparer
python -m delais.evaluer reglage
python -m delais.evaluer test
python -m delais.produire
```

La Ville met son fichier à jour. Vos chiffres seront donc un peu différents.

## Les tests

```bash
pytest
cd interface && npm ci && npm test
```
