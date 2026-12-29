"""Met les pages en une table et contrôle leur qualité : python -m delais.preparer"""

import json
import sys
from pathlib import Path

import duckdb

RACINE = Path(__file__).parent.parent
BRUT = RACINE / "donnees" / "brut"
BASE = BRUT / "demandes.duckdb"

TABLE = """
create or replace table demandes as
with lignes as (
    select
        id,
        nullif(trim(type), '') as type,
        nullif(trim(arrondissement), '') as arrondissement,
        try_cast(depot as timestamp) as depot,
        nullif(trim(statut), '') as statut,
        try_cast(fin as timestamp) as fin
    from read_csv(?, header = false, delim = ',', quote = '"', escape = '"', columns = {
        'id': 'bigint', 'type': 'varchar', 'arrondissement': 'varchar', 'depot': 'varchar',
        'provenance': 'varchar', 'statut': 'varchar', 'fin': 'varchar'
    })
)
select
    *,
    statut in ('Terminée', 'Refusée', 'Annulée', 'Supprimée') as fermee,
    epoch(fin - depot) / 86400 as duree
from lignes
"""

CONTROLES = {
    "lignes": "select count(*) from demandes",
    "lignes_repetees": "select count(*) - count(distinct id) from demandes",
    "statuts_inconnus": """
        select count(*) from demandes where statut is null or statut not in (
            'Terminée', 'Refusée', 'Annulée', 'Supprimée',
            'Acceptée', 'Prise en charge', 'Transmise pour traitement', 'Urgente', 'Réactivée')""",
    "dates_fautives": """
        select avg((depot is null or fin is null or fin < depot)::int) from demandes""",
    "types_vides": "select avg((type is null)::int) from demandes",
    "arrondissements_vides": "select avg((arrondissement is null)::int) from demandes",
    "fermetures_en_lot": """
        with lots as (
            select count(*) as n from demandes where fermee
            group by type, arrondissement, date_trunc('minute', fin))
        select sum(n) filter (n >= 20) / sum(n) from lots""",
    "mois_le_plus_faible": """
        with mois as (
            select date_trunc('month', depot) as m, count(*) as n from demandes
            where depot < (select date_trunc('month', max(depot)) from demandes) group by 1),
        habituel as (select month(m) as k, median(n) as med from mois group by 1)
        select min(n / med) from mois join habituel on month(m) = k""",
}


def assembler() -> dict:
    """Extrait le CSV de chaque page. Renvoie le total annoncé et la date du fichier."""
    with (BRUT / "demandes.csv").open("w", encoding="utf-8", newline="") as sortie:
        for page in sorted(BRUT.glob("page_*.json")):
            sortie.write(json.loads(page.read_text(encoding="utf-8"))["result"]["records"])
    return json.loads((BRUT / "source.json").read_text(encoding="utf-8"))


def controler(base, source: dict) -> dict:
    r = {}
    for nom, sql in CONTROLES.items():
        valeur = base.execute(sql).fetchone()[0]
        r[nom] = round(float(valeur or 0), 5) if isinstance(valeur, float) else int(valeur or 0)
    r["dernier_depot"], r["derniere_date"] = (
        f"{x:%Y-%m-%d %H:%M}"
        for x in base.execute(
            "select max(depot), max(greatest(depot, fin)) from demandes"
        ).fetchone()
    )
    regles = {
        "toutes les lignes": r["lignes"] == source["total"],
        "aucune ligne répétée": r["lignes_repetees"] == 0,
        "fichier inchangé pendant la lecture": source["avant"] == source["apres"],
        "statuts connus": r["statuts_inconnus"] == 0,
        "dates (0,1 % au plus)": r["dates_fautives"] <= 0.001,
        "types remplis (1 % au plus)": r["types_vides"] <= 0.01,
        "arrondissements remplis (1 % au plus)": r["arrondissements_vides"] <= 0.01,
        "lots (10 % au plus)": r["fermetures_en_lot"] <= 0.10,
        "aucun mois à moitié vide": r["mois_le_plus_faible"] >= 0.5,
    }
    return {"mesures": r, "regles": {k: bool(v) for k, v in regles.items()}, "source": source}


if __name__ == "__main__":
    source = assembler()
    BASE.unlink(missing_ok=True)
    with duckdb.connect(BASE) as base:
        base.execute(TABLE, [str(BRUT / "demandes.csv")])
        rapport = controler(base, source)
    texte = json.dumps(rapport, ensure_ascii=False, indent=1) + "\n"
    (RACINE / "resultats" / "qualite.json").write_text(texte, encoding="utf-8", newline="\n")
    print(texte)
    if not all(rapport["regles"].values()):
        sys.exit("Contrôle de qualité échoué : le calcul s'arrête.")
