import numpy as np
import pytest

from delais.courbes import JOURS
from delais.evaluer import part_dedans


def test_une_methode_parfaite_donne_80_pour_cent():
    rng = np.random.default_rng(1)
    for part_premier_jour in (0.05, 0.4, 0.95):
        masses = np.append(
            part_premier_jour, rng.dirichlet(np.ones(JOURS)) * (1 - part_premier_jour)
        )
        c = np.append(0, np.cumsum(masses)[:JOURS])
        assert np.sum(masses * part_dedans(c, np.arange(JOURS + 1))) == pytest.approx(0.8)


def test_une_methode_trop_sure_d_elle_est_vue():
    c = np.append(0, np.ones(JOURS))  # Prévoit que tout ferme le premier jour.
    assert part_dedans(c, np.array([0, 5, 90])).tolist() == pytest.approx([0.8, 0, 0])
