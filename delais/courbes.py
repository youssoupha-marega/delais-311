"""Courbes de Kaplan-Meier par type et arrondissement, calculées en SQL avec DuckDB.

La grille est en jours : la case 0 couvre les 24 premières heures. Une demande encore ouverte
compte comme « à risque » jusqu'à la date où on regarde, jamais au-delà.
"""

from datetime import date

import numpy as np
import pandas as pd

JOURS = 90
DELAIS = [3, 10, 30, 90]
MOIS = 24
MINIMUM = 100
SAISON = 45

# Vue du passé à la date T : ce qui est fermé après T est encore ouvert.
HISTOIRE = """
select
    type,
    arrondissement,
    least(
        {jours}, floor(epoch(least(case when fermee then fin else t end, t) - depot) / 86400)
    )::int as jour,
    (fermee and fin < t)::int as ferme,
    count(*) as n
from demandes, (select ?::timestamp as t)
where depot < t and depot >= t - interval {mois} month {saison}
group by all
"""

# Demandes déposées à 45 jours près du même moment de l'année que le milieu du mois prévu.
PRES = """
and least(
    abs(dayofyear(depot) - dayofyear(t + interval 14 day)),
    365 - abs(dayofyear(depot) - dayofyear(t + interval 14 day))
) <= {ecart}
"""


def histoire(base, t: date, saison: bool = False) -> pd.DataFrame:
    filtre = PRES.format(ecart=SAISON) if saison else ""
    return base.execute(HISTOIRE.format(jours=JOURS, mois=MOIS, saison=filtre), [t]).df()


def kaplan_meier(fermees: np.ndarray, sorties: np.ndarray) -> np.ndarray:
    """Part fermée après 0, 1, ..., 90 jours. Entrées : (groupes, 91 cases)."""
    a_risque = np.cumsum((fermees + sorties)[:, ::-1], axis=1)[:, ::-1]
    part = np.divide(fermees, a_risque, out=np.zeros_like(fermees, float), where=a_risque > 0)
    survie = np.cumprod(1 - part[:, :JOURS], axis=1)
    return np.concatenate([np.zeros((len(fermees), 1)), 1 - survie], axis=1)


def tableau(h: pd.DataFrame, cles: list[str]) -> tuple[pd.DataFrame, np.ndarray]:
    """Courbes et nombre de cas pour chaque groupe."""
    groupes = h.groupby(cles, sort=True, observed=True)["n"].sum().reset_index()
    rang = h[cles].merge(groupes[cles].reset_index(), on=cles, how="left")["index"].to_numpy()
    cases = np.zeros((2, len(groupes), JOURS + 1))
    np.add.at(cases, (h["ferme"].to_numpy(), rang, h["jour"].to_numpy()), h["n"].to_numpy())
    return groupes, kaplan_meier(cases[1], cases[0])


class Methodes:
    """Prévisions A, B et C apprises à une date donnée."""

    def __init__(self, base, t: date):
        self.tables = {}
        for nom, saison in (("annee", False), ("saison", True)):
            h = histoire(base, t, saison).dropna(subset=["type", "arrondissement"])
            ville, cv = tableau(h, ["type"])
            local, cl = tableau(h, ["type", "arrondissement"])
            self.tables[nom] = (
                {x: (n, c) for x, n, c in zip(ville["type"], ville["n"], cv, strict=True)},
                {
                    (x, a): (n, c)
                    for x, a, n, c in zip(
                        local["type"], local["arrondissement"], local["n"], cl, strict=True
                    )
                },
            )

    def cas(self, type_: str) -> int:
        return int(self.tables["annee"][0].get(type_, (0, None))[0])

    def courbe(self, methode: str, type_: str, arrondissement: str, k: int) -> np.ndarray:
        ville, local = self.tables["saison" if methode == "C" else "annee"]
        # Trop peu de cas à cette saison : C retombe sur l'année entière.
        base = ville[type_][1] if type_ in ville else self.tables["annee"][0][type_][1]
        if methode == "A":
            return base
        n, c = local.get((type_, arrondissement), (0, base))
        return (n * c + k * base) / (n + k)
