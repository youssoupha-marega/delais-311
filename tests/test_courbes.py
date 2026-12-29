from datetime import date

import duckdb
import numpy as np
import pytest

from delais.courbes import JOURS, Methodes, histoire, kaplan_meier, tableau
from delais.preparer import TABLE


def cases(durees):
    c = np.zeros((1, JOURS + 1))
    for d in durees:
        c[0, d] += 1
    return c


def test_sans_demande_ouverte_la_courbe_est_la_simple_proportion():
    c = kaplan_meier(cases([0, 0, 4, 20]), cases([]))[0]
    assert (c[0], c[1], c[5], c[21]) == (0, 0.5, 0.75, 1)


def test_exemple_calcule_a_la_main():
    # 4 demandes : fermées à 1 et 3 jours, encore ouvertes à 2 et 5 jours.
    # Reste : 3/4 après la première, puis 3/4 x 1/2 = 3/8 après la seconde.
    c = kaplan_meier(cases([1, 3]), cases([2, 5]))[0]
    assert c[2] == pytest.approx(1 / 4)
    assert c[4] == pytest.approx(5 / 8)


def test_oublier_les_demandes_ouvertes_raccourcirait_les_delais():
    avec = kaplan_meier(cases([1, 1, 2]), cases([10] * 7))[0]
    sans = kaplan_meier(cases([1, 1, 2]), cases([]))[0]
    assert avec[30] == pytest.approx(0.3)
    assert sans[30] == 1


@pytest.fixture
def base(tmp_path):
    lignes = [
        # Fermée avant la date d'apprentissage.
        "1,Nid-de-poule,Verdun,2025-01-01T08:00:00,Mobile,Terminée,2025-01-04T09:00:00",
        # Fermée après : le 1er février, on ne doit pas le savoir.
        "2,Nid-de-poule,Verdun,2025-01-22T08:00:00,Mobile,Terminée,2025-02-10T09:00:00",
        # Toujours ouverte, avec un vieux dernier statut.
        "3,Nid-de-poule,Verdun,2025-01-02T00:00:00,Mobile,Acceptée,2025-01-03T00:00:00",
        # Déposée après la date d'apprentissage.
        "4,Nid-de-poule,Verdun,2025-02-01T00:00:00,Mobile,Terminée,2025-02-02T00:00:00",
    ]
    fichier = tmp_path / "d.csv"
    fichier.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    b = duckdb.connect()
    b.execute(TABLE, [str(fichier)])
    return b


def test_le_passe_ne_connait_pas_le_futur(base):
    h = histoire(base, date(2025, 2, 1))
    vues = sorted(zip(h["jour"].tolist(), h["ferme"].tolist(), strict=True))
    # n° 1 fermée au jour 3 ; n° 2 encore ouverte à 9 jours ; n° 3 ouverte à 30 jours.
    assert vues == [(3, 1), (9, 0), (30, 0)]


def test_saison_garde_les_jours_proches_meme_au_changement_d_annee(base):
    assert histoire(base, date(2025, 1, 25), saison=True)["n"].sum() == 3
    assert histoire(base, date(2025, 7, 1), saison=True).empty


def test_peu_de_cas_rapproche_de_la_ville(base):
    m = Methodes(base, date(2025, 2, 1))
    ville = m.courbe("A", "Nid-de-poule", "Verdun", 0)
    ailleurs = m.courbe("B", "Nid-de-poule", "Lachine", 10)
    assert np.allclose(ville, ailleurs)
    _, c = tableau(histoire(base, date(2025, 2, 1)), ["type"])
    assert np.allclose(ville, c[0])
