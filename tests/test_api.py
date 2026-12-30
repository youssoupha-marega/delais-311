import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

from delais.api import RACINE, app
from delais.produire import TYPES_DU_JEU


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_chaque_choix_a_une_courbe_qui_monte(client):
    choix = client.get("/api/choix").json()
    assert len(choix["types"]) > 200
    for type_ in (choix["types"][0]["nom"], choix["types"][-1]["nom"]):
        for arrondissement in choix["arrondissements"]:
            r = client.get("/api/delai", params={"type": type_, "arrondissement": arrondissement})
            courbe = r.json()["courbe"]
            assert len(courbe) == 91 and courbe[0] == 0 and courbe == sorted(courbe)
            assert sum(r.json()["motifs"].values()) == pytest.approx(1, abs=0.001)


def test_type_inconnu(client):
    r = client.get("/api/delai", params={"type": "Licorne", "arrondissement": "Verdun"})
    assert r.status_code == 404
    assert "Pas assez de cas" in r.json()["detail"]


def test_les_demandes_a_deviner_ne_permettent_pas_de_les_retrouver(client):
    champs = {"id", "type", "arrondissement", "mois", "tranche", "courbe", "bas", "moitie", "haut"}
    assert set(client.get("/api/deviner", params={"id": 0}).json()) == champs
    with sqlite3.connect(RACINE / "donnees" / "resume.db") as base:
        types = {t for (t,) in base.execute("select distinct type from parties")}
        mois = {m for (m,) in base.execute("select distinct mois from parties")}
    assert types <= set(TYPES_DU_JEU)
    assert all(len(m) == 7 for m in mois)
    assert client.get("/api/deviner", params={"id": 10**6}).status_code == 404


def test_l_ecart_du_test_suit_l_arrondissement(client):
    type_ = client.get("/api/choix").json()["types"][0]["nom"]
    r = client.get("/api/delai", params={"type": type_, "arrondissement": "Outremont"}).json()
    assert r["ecart_arrondissement"] > 5


def test_la_decision_publiee_respecte_le_protocole():
    r = json.loads((RACINE / "resultats" / "test.json").read_text(encoding="utf-8"))
    b, c = r["B_contre_A"], r["C_contre_B"]
    assert r["methode"] == "B" and r["calibree"]
    assert b["gain"] >= 0.05 and b["bas"] > 0 and b["arrondissements_gagnes"] >= 2 / 3
    assert not c["accepte"]
    qualite = json.loads((RACINE / "resultats" / "qualite.json").read_text(encoding="utf-8"))
    assert all(qualite["regles"].values())


def test_un_numero_immense_est_refuse(client):
    assert client.get("/api/deviner", params={"id": 10**20}).status_code == 422
