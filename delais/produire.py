"""Écrit la petite base lue par le site : python -m delais.produire"""

import json
import sqlite3

import duckdb
import numpy as np
import pandas as pd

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
    id integer primary key, type text, arrondissement text, depot text, courbe text, duree real
);
create table infos (cle text primary key, valeur text);
"""

MOTIFS = """
select type, arrondissement, statut, count(*) as n
from demandes, (select ?::timestamp as t)
where fermee and depot < t and depot >= t - interval {mois} month
group by all
"""

# Demandes prises au hasard dans le test, avec un tirage que n'importe qui peut refaire.
TIRAGE = """
select id, type, arrondissement, depot, case when fermee then duree end as duree
from demandes
where depot >= ? and depot < ?::timestamp + interval 1 month
    and type is not null and arrondissement is not null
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
        arrondissements = sorted({a for _, a in locaux})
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
            tirage = base.execute(TIRAGE.format(n=PAR_MOIS), [mois, mois]).df()
            for r in tirage.itertuples():
                if passe.cas(r.type) >= MINIMUM:
                    c = en_milliemes(passe.courbe(methode, r.type, r.arrondissement, k))
                    duree = None if pd.isna(r.duree) else round(r.duree, 2)
                    depot = f"{r.depot:%Y-%m-%d}"
                    parties.append((len(parties), r.type, r.arrondissement, depot, c, duree))
        sortie.executemany("insert into parties values (?, ?, ?, ?, ?, ?)", parties)
        infos = {"jusqu_au": f"{t:%Y-%m-%d}", "methode": methode, "mois": MOIS}
        sortie.executemany("insert into infos values (?, ?)", list(infos.items()))
    types = len({x[0] for x in lignes})
    print(types, "types,", len(arrondissements), "arrondissements,", len(parties), "parties,")
    print(round(RESUME.stat().st_size / 1e6, 1), "Mo")
