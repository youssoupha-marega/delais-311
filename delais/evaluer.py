"""Applique docs/protocole.md : python -m delais.evaluer reglage | test"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from functools import partial

import duckdb
import numpy as np
import pandas as pd

from delais.courbes import DELAIS, JOURS, MINIMUM, Methodes
from delais.preparer import BASE, RACINE

PERIODES = {
    "reglage": [date(2024, m, 1) for m in range(9, 13)] + [date(2025, m, 1) for m in range(1, 6)],
    "test": [date(2025, m, 1) for m in range(9, 13)] + [date(2026, m, 1) for m in range(1, 9)],
}
K = [10, 30, 100, 300]
ASSEZ = 500  # Demandes nécessaires pour publier un écart par type ou par arrondissement.

ARRIVEES = """
select
    type,
    arrondissement,
    date_trunc('week', depot)::date as semaine,
    least(floor(case when fermee then duree else 1e6 end), {jours})::int as jour,
    count(*) as n
from demandes
where depot >= ? and depot < ?::timestamp + interval 1 month
    and type is not null and arrondissement is not null
group by all
"""


def part_dedans(c: np.ndarray, jour: np.ndarray) -> np.ndarray:
    """Part de chaque demande dans la fourchette de 10 à 90 %.

    Une case d'un jour peut être à cheval sur une borne : on compte alors la partie dedans.
    Une méthode bien calibrée donne donc 80 % en moyenne, même avec des jours entiers.
    """
    bornes = np.append(c, 1.0)
    bas, haut = bornes[jour], bornes[jour + 1]
    largeur = haut - bas
    commun = np.clip(np.minimum(haut, 0.9) - np.maximum(bas, 0.1), 0, None)
    pleine = ((bas >= 0.1) & (bas <= 0.9)).astype(float)
    return np.divide(commun, largeur, out=pleine, where=largeur > 1e-12)


def un_mois(t: date, variantes: list[tuple[str, int]]) -> tuple[pd.DataFrame, dict]:
    """Erreurs du mois pour chaque variante, additionnées par type, arrondissement et semaine."""
    with duckdb.connect(BASE, read_only=True) as base:
        m = Methodes(base, t)
        a = base.execute(ARRIVEES.format(jours=JOURS), [t, t]).df()
    connus = a["type"].map(m.cas) >= MINIMUM
    bilan = {"demandes": int(a["n"].sum()), "sans_assez_de_cas": int(a.loc[~connus, "n"].sum())}
    a = a[connus]
    lignes = []
    for (type_, arr), g in a.groupby(["type", "arrondissement"], observed=True):
        n, jour = g["n"].to_numpy(), g["jour"].to_numpy()
        for methode, k in variantes:
            c = m.courbe(methode, type_, arr, k)
            ligne = {"type": type_, "arr": arr, "semaine": g["semaine"], "n": n}
            ligne |= {"mois": t, "methode": methode, "k": k}
            for h in DELAIS:
                ferme = jour < h
                ligne[f"brier_{h}"] = n * (c[h] - ferme) ** 2
                ligne[f"prevu_{h}"] = n * c[h]
                ligne[f"reel_{h}"] = n * ferme
            ligne["dedans"] = n * part_dedans(c, jour)
            # Même fourchette lue en jours entiers, comme sur le site.
            bas, haut = np.searchsorted(c, 0.10), np.searchsorted(c, 0.90)
            ligne["dedans_jours"] = n * ((jour + 1 >= bas) & ((haut > JOURS) | (jour < haut)))
            lignes.append(pd.DataFrame(ligne))
    d = pd.concat(lignes)
    return d.groupby(["mois", "type", "arr", "semaine", "methode", "k"], as_index=False).sum(
        numeric_only=True
    ), bilan


def scores(d: pd.DataFrame) -> dict:
    n = d["n"].sum()
    r = {
        "demandes": int(n),
        "brier": round(float(sum(d[f"brier_{h}"].sum() for h in DELAIS) / n / len(DELAIS)), 5),
    }
    for h in DELAIS:
        prevu, reel = d[f"prevu_{h}"].sum() / n, d[f"reel_{h}"].sum() / n
        r[f"apres_{h}"] = {
            "brier": round(float(d[f"brier_{h}"].sum() / n), 5),
            "prevu": round(float(prevu), 4),
            "reel": round(float(reel), 4),
        }
    r["fourchette"] = round(float(d["dedans"].sum() / n), 4)
    r["fourchette_en_jours"] = round(float(d["dedans_jours"].sum() / n), 4)
    return r


def comparer(d: pd.DataFrame, nouvelle: str, ancienne: str, tirages: int = 5000) -> dict:
    d = d.assign(b=sum(d[f"brier_{h}"] for h in DELAIS))
    par_semaine = d.pivot_table(index="semaine", columns="methode", values="b", aggfunc="sum")
    x = par_semaine[[nouvelle, ancienne]].to_numpy()
    choix = np.random.default_rng(0).integers(len(x), size=(tirages, len(x)))
    tn, ta = x[choix].sum(axis=1).T
    bas, haut = np.percentile(1 - tn / ta, [2.5, 97.5])
    arr = d.pivot_table(index="arr", columns="methode", values="b", aggfunc="sum")
    grands = d[d["methode"] == nouvelle].groupby("arr")["n"].sum() >= ASSEZ
    gagnes = float((arr[nouvelle] < arr[ancienne]).mean())
    gain = float(1 - x[:, 0].sum() / x[:, 1].sum())
    return {
        "gain": round(gain, 4),
        "bas": round(float(bas), 4),
        "haut": round(float(haut), 4),
        "arrondissements_gagnes": round(gagnes, 3),
        "arrondissements": len(arr),
        "grands_gagnes": int((arr[nouvelle] < arr[ancienne])[grands].sum()),
        "grands": int(grands.sum()),
        "accepte": bool(gain >= 0.05 and bas > 0 and gagnes >= 2 / 3),
    }


def calibree(s: dict) -> bool:
    ecarts = [abs(s[f"apres_{h}"]["prevu"] - s[f"apres_{h}"]["reel"]) for h in DELAIS]
    return max(ecarts) <= 0.05 and 0.75 <= s["fourchette"] <= 0.87


if __name__ == "__main__":
    periode = sys.argv[1]
    dossier = RACINE / "resultats"
    if periode == "reglage":
        variantes = [("A", 0)] + [(m, k) for m in "BC" for k in K]
    else:
        choix = json.loads((dossier / "reglage.json").read_text(encoding="utf-8"))["k"]
        variantes = [("A", 0), ("B", choix["B"]), ("C", choix["C"])]
    with ProcessPoolExecutor(6) as groupe:
        mois = list(groupe.map(partial(un_mois, variantes=variantes), PERIODES[periode]))
    d = pd.concat([x for x, _ in mois])
    resume = {
        "demandes": sum(b["demandes"] for _, b in mois),
        "sans_assez_de_cas": sum(b["sans_assez_de_cas"] for _, b in mois),
        "scores": {f"{m}{k or ''}": scores(g) for (m, k), g in d.groupby(["methode", "k"])},
    }
    if periode == "reglage":
        resume["k"] = {m: min(K, key=lambda k: resume["scores"][f"{m}{k}"]["brier"]) for m in "BC"}
    else:
        b, c = comparer(d, "B", "A"), comparer(d, "C", "B")
        methode = "A"
        if b["accepte"]:
            methode = "C" if c["accepte"] else "B"
        k = dict(variantes)[methode]
        retenue = resume["scores"][f"{methode}{k or ''}"]
        resume |= {"B_contre_A": b, "C_contre_B": c, "methode": methode, "k": k}
        resume["calibree"] = calibree(retenue)
        g = d[d["methode"] == methode]
        resume["par_mois"] = {f"{m:%Y-%m}": scores(x) for m, x in g.groupby("mois")}
        resume["par_arrondissement"] = {a: scores(x) for a, x in g.groupby("arr")}
        resume["par_type"] = {a: scores(x) for a, x in g.groupby("type") if x["n"].sum() >= ASSEZ}
    texte = json.dumps(resume, ensure_ascii=False, indent=1) + "\n"
    (dossier / f"{periode}.json").write_text(texte, encoding="utf-8", newline="\n")
    apercu = {k: v for k, v in resume.items() if not k.startswith("par_")}
    print(json.dumps(apercu, ensure_ascii=False, indent=1))
