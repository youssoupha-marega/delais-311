"""Écrit la petite base lue par le site : python -m delais.produire"""

import json
import sqlite3
from collections import Counter

import duckdb
import numpy as np

from delais.courbes import MINIMUM, MOIS, Methodes
from delais.evaluer import PERIODES
from delais.preparer import BASE, RACINE

RESUME = RACINE / "donnees" / "resume.db"
PAR_MOIS = 40

SCHEMA = """
create table courbes (
    type text, arrondissement text, cas_ville integer, cas_local integer,
    courbe text, motifs text, primary key (type, arrondissement)
);
create table parties (
    id integer primary key, type text, arrondissement text, mois text, courbe text, tranche integer
);
create table infos (cle text primary key, valeur text);
"""

MOTIFS = """
select type, arrondissement, statut, count(*) as n
from demandes, (select ?::timestamp as t)
where fermee and depot < t and depot >= t - interval {mois} month
group by all
"""

# Le jeu ne doit permettre à personne de retrouver une demande dans le fichier de la Ville.
# Seulement l'espace public, jamais un logement ni une personne.
TYPES_DU_JEU = [
    "Dépôt illégal - Déchets",
    "Nid-de-poule",
    "Nettoyage du domaine public",
    "Pavage - Réparation",
    "Opération déneigement",
    "Éclairage existant - Entretien",
    "Feux de circulation - Entretien",
    "Signalisation - Circulation - Études",
    "Élagage",
    "Balai mécanique",
    "Puisard/TH-Refoulement/Débordement/Blocage",
    "Signalisation écrite -  Entretien",
    "Trottoir glissant",
    "Chaussée glissante",
    "Branche tombée",
    "Parc - Propreté",
    "Mobilier urbain",
    "Débris sur la voie publique",
    "Graffitis - Domaine public",
    "Panier de rue à vider",
]

# Tirage au hasard que n'importe qui peut refaire. Il faut 5 demandes de même type, mois,
# arrondissement et tranche. La date et la durée exactes ne sont jamais gardées.
TIRAGE = """
select
    type,
    arrondissement,
    case
        when not fermee or duree >= 90 then 4
        when duree >= 30 then 3
        when duree >= 10 then 2
        when duree >= 3 then 1
        else 0
    end as tranche
from demandes
where depot >= ? and depot < ?::timestamp + interval 1 month and type in (select unnest(?))
    and arrondissement is not null
qualify count(*) over (partition by type, arrondissement, tranche) >= 5
order by hash(id) limit {n}
"""


def en_milliemes(courbe: np.ndarray) -> str:
    return json.dumps(np.round(courbe * 1000).astype(int).tolist(), separators=(",", ":"))


if __name__ == "__main__":
    test = json.loads((RACINE / "resultats" / "test.json").read_text(encoding="utf-8"))
    methode, k = test["methode"], test["k"]
    RESUME.unlink(missing_ok=True)
    with duckdb.connect(BASE, read_only=True) as base, sqlite3.connect(RESUME) as sortie:
        sortie.executescript(SCHEMA)
        t = base.execute("select max(depot) from demandes").fetchone()[0]
        m = Methodes(base, t)
        motifs = base.execute(MOTIFS.format(mois=MOIS), [t]).df()
        ville = motifs.groupby(["type", "statut"])["n"].sum()
        villes, locaux = m.tables["annee"]
        par_arr = Counter()
        for (_, a), (n, _) in locaux.items():
            par_arr[a] += n
        arrondissements = sorted(a for a, n in par_arr.items() if n >= MINIMUM)
        lignes = []
        for type_ in sorted(villes):
            if m.cas(type_) < MINIMUM:
                continue
            repartition = json.dumps(ville[type_].to_dict(), ensure_ascii=False)
            for a in arrondissements:
                n = int(locaux.get((type_, a), (0, None))[0])
                courbe = en_milliemes(m.courbe(methode, type_, a, k))
                lignes.append((type_, a, m.cas(type_), n, courbe, repartition))
        sortie.executemany("insert into courbes values (?, ?, ?, ?, ?, ?)", lignes)
        parties = []
        for mois in PERIODES["test"]:
            passe = Methodes(base, mois)
            tirage = base.execute(TIRAGE.format(n=PAR_MOIS), [mois, mois, TYPES_DU_JEU]).df()
            for r in tirage.itertuples():
                c = en_milliemes(passe.courbe(methode, r.type, r.arrondissement, k))
                n = len(parties)
                parties.append((n, r.type, r.arrondissement, f"{mois:%Y-%m}", c, r.tranche))
        sortie.executemany("insert into parties values (?, ?, ?, ?, ?, ?)", parties)
        infos = {"jusqu_au": f"{t:%Y-%m-%d}", "methode": methode, "mois": MOIS}
        sortie.executemany("insert into infos values (?, ?)", list(infos.items()))
    types = len({x[0] for x in lignes})
    print(types, "types,", len(arrondissements), "arrondissements,", len(parties), "parties,")
    print(round(RESUME.stat().st_size / 1e6, 1), "Mo")
