"""API et page web des délais du 311."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import date
from functools import cache
from pathlib import Path
from random import randrange
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from delais.protection import proteger

RACINE = Path(__file__).parent.parent
RESUME = RACINE / "donnees" / "resume.db"
Texte = Annotated[str, Query(max_length=200)]


class TypeDemande(BaseModel):
    nom: str
    cas: int = Field(description="Demandes dans toute la ville, sur 24 mois")


class Choix(BaseModel):
    types: list[TypeDemande]
    arrondissements: list[str]
    jusqu_au: date


class Courbe(BaseModel):
    courbe: list[float] = Field(description="Part fermée après 0, 1, ..., 90 jours")
    bas: int | None = Field(description="Jour où 10 % des demandes sont fermées")
    moitie: int | None = Field(description="Jour où la moitié est fermée, vide si plus de 90")
    haut: int | None = Field(description="Jour où 90 % sont fermées, vide si plus de 90")


class Delai(Courbe):
    type: str
    arrondissement: str
    cas_ville: int
    cas_local: int
    ecart_arrondissement: float | None = Field(
        description="Plus grand écart entre prévu et réel pendant le test, en points. "
        "Vide si moins de 500 demandes."
    )
    ecart_type: float | None = Field(description="Même mesure, pour ce type de demande")
    motifs: dict[str, float] = Field(description="Part de chaque motif de fermeture, en ville")


class Partie(Courbe):
    id: int
    type: str
    arrondissement: str
    mois: str = Field(description="Mois du dépôt. La date exacte n'est pas donnée.")
    tranche: int = Field(
        description="0 : moins de 3 jours, 1 : 3 à 10, 2 : 10 à 30, 3 : 30 à 90, 4 : plus"
    )


class Sante(BaseModel):
    statut: str
    donnees_jusqu_au: date


def connexion() -> Iterator[sqlite3.Connection]:
    adresse = f"{RESUME.as_uri()}?mode=ro"
    with closing(sqlite3.connect(adresse, uri=True, check_same_thread=False)) as base:
        base.row_factory = sqlite3.Row
        yield base


Base = Annotated[sqlite3.Connection, Depends(connexion)]


def lire_courbe(texte: str) -> dict:
    milliemes = json.loads(texte)

    def jour(part: int) -> int | None:
        return next((j for j, c in enumerate(milliemes) if c >= part), None)

    return {
        "courbe": [c / 1000 for c in milliemes],
        "bas": jour(100),
        "moitie": jour(500),
        "haut": jour(900),
    }


@cache
def resultats(nom: str) -> dict:
    return json.loads((RACINE / "resultats" / f"{nom}.json").read_text(encoding="utf-8"))


def ecart(groupe: str, nom: str) -> float | None:
    s = resultats("test")[groupe].get(nom)
    if s is None or s["demandes"] < 500:
        return None
    points = (s[f"apres_{j}"] for j in (3, 10, 30, 90))
    return round(100 * max(abs(p["prevu"] - p["reel"]) for p in points), 1)


app = FastAPI(
    title="Délais du 311",
    version="1.0.0",
    description=(
        "Parmi 100 demandes semblables au 311 de Montréal, combien sont fermées après 3, 10, 30 "
        "ou 90 jours ?\n\n**Projet indépendant, sans lien avec la Ville de Montréal.** « Fermée » "
        "ne veut pas dire « réglée ». Données : Ville de Montréal, CC BY 4.0."
    ),
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
proteger(app)


@app.get("/api/choix", tags=["Délais"], summary="Types de demandes et arrondissements")
def choix(base: Base) -> Choix:
    types = base.execute(
        "select distinct type as nom, cas_ville as cas from courbes order by cas desc"
    ).fetchall()
    arr = base.execute("select distinct arrondissement from courbes order by 1").fetchall()
    jusqu = base.execute("select valeur from infos where cle = 'jusqu_au'").fetchone()
    return Choix(
        types=[TypeDemande(**dict(t)) for t in types],
        arrondissements=[a[0] for a in arr],
        jusqu_au=jusqu[0],
    )


@app.get("/api/delai", tags=["Délais"], summary="100 demandes semblables")
def delai(base: Base, type: Texte, arrondissement: Texte) -> Delai:
    r = base.execute(
        "select * from courbes where type = ? and arrondissement = ?", (type, arrondissement)
    ).fetchone()
    if r is None:
        raise HTTPException(404, "Pas assez de cas pour ce type de demande.")
    motifs = json.loads(r["motifs"])
    total = sum(motifs.values())
    return Delai(
        type=type,
        arrondissement=arrondissement,
        cas_ville=r["cas_ville"],
        cas_local=r["cas_local"],
        ecart_arrondissement=ecart("par_arrondissement", arrondissement),
        ecart_type=ecart("par_type", type),
        motifs={k: round(v / total, 4) for k, v in motifs.items()},
        **lire_courbe(r["courbe"]),
    )


@app.get("/api/deviner", tags=["Preuves"], summary="Une vraie demande du test, au hasard")
def deviner(base: Base, id: Annotated[int | None, Query(ge=0, le=2**31)] = None) -> Partie:
    total = base.execute("select count(*) from parties").fetchone()[0]
    numero = randrange(total) if id is None else id
    r = base.execute("select * from parties where id = ?", (numero,)).fetchone()
    if r is None:
        raise HTTPException(404, "Cette demande n'existe pas.")
    champs = {k: r[k] for k in ("id", "type", "arrondissement", "mois", "tranche")}
    return Partie(**champs, **lire_courbe(r["courbe"]))


@app.get("/api/evaluation", tags=["Preuves"], summary="Le test complet")
def evaluation() -> dict:
    return resultats("test")


@app.get("/api/qualite", tags=["Preuves"], summary="Les contrôles de qualité des données")
def qualite() -> dict:
    return resultats("qualite")


@app.get("/api/sante", tags=["Service"], summary="État du service")
def sante(base: Base) -> Sante:
    jusqu = base.execute("select valeur from infos where cle = 'jusqu_au'").fetchone()[0]
    return Sante(statut="ok", donnees_jusqu_au=jusqu)


for chemin, dossier in (("/guide", RACINE / "site"), ("/", RACINE / "interface" / "dist")):
    if dossier.exists():
        app.mount(chemin, StaticFiles(directory=dossier, html=True), name=dossier.name)
