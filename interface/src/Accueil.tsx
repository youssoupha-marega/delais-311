import { useState } from "react";
import { dateLongue, entier, fourchette, pourcent, reponse, useApi, type Choix, type Delai, type Evaluation } from "./api";
import { Points } from "./Points";

const DEPART = { type: "Nid-de-poule", arr: "Rosemont - La Petite-Patrie" };

export function Accueil() {
  const { donnees: choix, erreur } = useApi<Choix>("/api/choix");
  const [type, setType] = useState("");
  const [arr, setArr] = useState("");
  const typeVu = type || choix?.types.find((t) => t.nom === DEPART.type)?.nom || choix?.types[0].nom || "";
  const arrVu = arr || choix?.arrondissements.find((a) => a === DEPART.arr) || choix?.arrondissements[0] || "";
  const adresse = choix ? `/api/delai?${new URLSearchParams({ type: typeVu, arrondissement: arrVu })}` : null;
  const { donnees: d } = useApi<Delai>(adresse);
  const { donnees: e } = useApi<Evaluation>("/api/evaluation");
  const test = e?.scores[`${e.methode}${e.k || ""}`];
  const alertes = d ? ([[d.ecart_type, "pour ce type de demande"], [d.ecart_arrondissement, "dans cet arrondissement"]] as const)
    .flatMap(([v, ou]) => (v !== null && v > 5 ? [`${entier(v)} points ${ou}`] : [])) : [];
  if (erreur) return <p className="avis">Les données ne répondent pas. Rechargez la page dans un instant.</p>;
  if (!choix) return <p className="avis">Lecture des données…</p>;
  const alphabet = [...choix.types].sort((a, b) => a.nom.localeCompare(b.nom, "fr"));
  return (
    <>
      <header className="entete">
        <h1>Une demande au 311, ça prend combien de temps ?</h1>
        <p>Choisissez un type de demande. Chaque point est une demande semblable sur 100, déposée à Montréal depuis deux ans.</p>
      </header>
      <div className="selection">
        <label>Type de demande
          <select value={typeVu} onChange={(e) => setType(e.target.value)}>
            <optgroup label="Les plus fréquentes">
              {choix.types.slice(0, 12).map((t) => <option key={t.nom}>{t.nom}</option>)}
            </optgroup>
            <optgroup label="Toutes, de A à Z">
              {alphabet.map((t) => <option key={t.nom}>{t.nom}</option>)}
            </optgroup>
          </select>
        </label>
        <label>Arrondissement
          <select value={arrVu} onChange={(e) => setArr(e.target.value)}>
            {choix.arrondissements.map((a) => <option key={a}>{a}</option>)}
          </select>
        </label>
      </div>
      {d && (
        <div className="reponse" aria-live="polite">
          <h2>{reponse(d)}</h2>
          <p>Voici 100 demandes semblables, selon le temps avant leur fermeture.</p>
          <Points courbe={d.courbe} />
          <p className="phrase">{fourchette(d)}</p>
          <p className="note">
            Calculé sur {entier(d.cas_ville)} demandes en ville, dont {entier(d.cas_local)} dans cet arrondissement, jusqu'au{" "}
            {dateLongue(choix.jusqu_au)}.{" "}
            {d.cas_local < 30 && "Peu de cas ici : le résultat s'appuie surtout sur toute la ville."}
          </p>
          {test && (
            <p>
              Testé sur 12 mois jamais vus, toutes demandes confondues : {entier(100 * test.apres_10.prevu)} fermetures prévues en 10 jours
              sur 100, {entier(100 * test.apres_10.reel)} en réalité. <a href="#/preuves">Voir les preuves</a>
            </p>
          )}
          {alertes.length > 0 && (
            <p className="alerte">
              <strong>À lire avec prudence.</strong> Pendant le test, le calcul s'est trompé jusqu'à {alertes.join(", et jusqu'à ")}.
            </p>
          )}
        </div>
      )}
      <section className="deux">
        <div>
          <h2>« Fermée » ne veut pas dire « réglée »</h2>
          <p>La Ville ferme une demande quand elle est terminée, mais aussi quand elle est refusée ou annulée. « Terminée » est le mot de la
            Ville : il ne prouve pas que le problème est réparé. Voici les
            motifs pour ce type de demande, dans toute la ville.</p>
        </div>
        {d && (
          <ul className="motifs">
            {Object.entries(d.motifs).sort((a, b) => b[1] - a[1]).map(([nom, part]) => (
              <li key={nom}><span>{nom}</span><b>{part < 0.01 ? "moins de 1 %" : pourcent(part)}</b></li>
            ))}
          </ul>
        )}
      </section>
      <p className="suite-page"><a className="bouton" href="#/deviner">Deviner le délai d'une vraie demande</a></p>
    </>
  );
}
