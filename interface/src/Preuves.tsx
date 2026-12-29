import { useState } from "react";
import { DELAIS, entier, pourcent, useApi, type Evaluation, type Scores } from "./api";

const point = (s: Scores, j: (typeof DELAIS)[number]) => s[`apres_${j}`];
const ecart = (s: Scores, j: (typeof DELAIS)[number]) => 100 * (point(s, j).prevu - point(s, j).reel);
const nomMois = (m: string, style: "long" | "short") =>
  new Date(`${m}-15T12:00`).toLocaleDateString("fr-CA", { month: style, year: style === "long" ? "numeric" : undefined });

function ParMois({ mois }: { mois: Record<string, Scores> }) {
  const [j, setJ] = useState<(typeof DELAIS)[number]>(10);
  const [vu, setVu] = useState<number | null>(null);
  const lignes = Object.entries(mois);
  const [L, H, g, b] = [760, 340, 62, 40];
  const x = (i: number) => g + 16 + (i / (lignes.length - 1)) * (L - g - 40);
  const y = (v: number) => 12 + (1 - v) * (H - b - 12);
  const trace = (cle: "prevu" | "reel") => lignes.map(([, s], i) => `${i ? "L" : "M"}${x(i)} ${y(point(s, j)[cle])}`).join("");
  return (
    <>
      <div className="choix" role="group" aria-label="Délai">
        {DELAIS.map((d) => <button key={d} aria-pressed={d === j} onClick={() => setJ(d)}>{d} jours</button>)}
      </div>
      <figure className="courbe-mois">
        <div className="cle">
          <span><svg viewBox="0 0 34 10" aria-hidden="true"><path d="M0 5H34" className="serie-prevu" /></svg>Prévu</span>
          <span><svg viewBox="0 0 34 10" aria-hidden="true"><path d="M0 5H34" className="serie-reel" /></svg>Réel</span>
        </div>
        <div className="lecture" aria-live="polite">
          {vu === null ? "Touchez un mois pour lire les chiffres." : (
            <><strong>{nomMois(lignes[vu][0], "long")}</strong> : {pourcent(point(lignes[vu][1], j).prevu, 1)} prévu,{" "}
              {pourcent(point(lignes[vu][1], j).reel, 1)} réel</>
          )}
        </div>
        <svg viewBox={`0 0 ${L} ${H}`} role="img" aria-label={`Part des demandes fermées en ${j} jours, prévue et réelle, par mois`}>
          {[0, 0.25, 0.5, 0.75, 1].map((v) => (
            <g key={v}><line x1={g} x2={L - 8} y1={y(v)} y2={y(v)} className="grille" /><text x={g - 8} y={y(v) + 4} textAnchor="end">{v * 100}</text></g>
          ))}
          <path d={trace("prevu")} className="serie-prevu" />
          <path d={trace("reel")} className="serie-reel" />
          {lignes.map(([m, s], i) => (
            <g key={m} onPointerEnter={() => setVu(i)} onPointerDown={() => setVu(i)}>
              <rect x={x(i) - 28} y={0} width={56} height={H} fill="transparent" />
              <circle cx={x(i)} cy={y(point(s, j).prevu)} r={vu === i ? 6 : 4} className="pt-prevu" />
              <circle cx={x(i)} cy={y(point(s, j).reel)} r={vu === i ? 6 : 4} className="pt-reel" />
              {i % 3 === 0 && <text x={x(i)} y={H - 8} textAnchor="middle">{nomMois(m, "short")}</text>}
            </g>
          ))}
        </svg>
        <figcaption className="note">Demandes fermées en {j} jours, sur 100. Chaque mois est prévu avec le passé seulement.</figcaption>
      </figure>
    </>
  );
}

export function Preuves() {
  const { donnees: e, erreur } = useApi<Evaluation>("/api/evaluation");
  if (erreur) return <p className="avis">Les résultats ne répondent pas.</p>;
  if (!e) return <p className="avis">Lecture des résultats…</p>;
  const choisi = e.scores[`${e.methode}${e.k || ""}`];
  const arr = Object.entries(e.par_arrondissement).filter(([, s]) => s.demandes >= 500);
  const faibles = arr.filter(([, s]) => DELAIS.some((j) => Math.abs(ecart(s, j)) > 5));
  const types = Object.entries(e.par_type);
  const typesFaibles = types
    .map(([nom, s]) => ({ nom, pire: DELAIS.map((j) => ecart(s, j)).reduce((a, b) => (Math.abs(b) > Math.abs(a) ? b : a)) }))
    .filter((t) => Math.abs(t.pire) > 5)
    .sort((a, b) => Math.abs(b.pire) - Math.abs(a.pire));
  return (
    <>
      <header className="entete">
        <h1>Peut‑on s'y fier ?</h1>
        <p>
          Le calcul a été testé sur {entier(e.demandes - e.sans_assez_de_cas)} demandes, mois après mois, de septembre 2025 à août 2026. Il ne
          connaissait que le passé.
        </p>
      </header>
      <div className="chiffres">
        {([10, 30] as const).map((j) => (
          <div key={j}>
            <b>{entier(100 * point(choisi, j).prevu)} prévues, {entier(100 * point(choisi, j).reel)} réelles</b>
            <span>demandes fermées en {j} jours, sur 100</span>
          </div>
        ))}
        <div><b>{pourcent(e.B_contre_A.gain)} d'erreur en moins</b><span>en tenant compte de l'arrondissement, plutôt que de la ville seule</span></div>
      </div>
      <section>
        <h2>Prévu et réel, mois par mois</h2>
        <ParMois mois={e.par_mois} />
      </section>
      <section>
        <h2>Où le calcul se trompe</h2>
        <p>
          En moyenne, tout va bien. Mais dans {faibles.length} arrondissements sur {arr.length}, l'écart dépasse 5 points pour au moins un
          délai. C'est aussi le cas de {typesFaibles.length} types de demandes sur {types.length}. Le site l'indique quand vous les choisissez.
        </p>
        <div className="defile">
          <table>
            <thead><tr><th>Écart en points</th>{DELAIS.map((j) => <th key={j}>{j} jours</th>)}<th>Demandes</th></tr></thead>
            <tbody>
              {arr.map(([nom, s]) => (
                <tr key={nom}>
                  <th scope="row">{nom}</th>
                  {DELAIS.map((j) => {
                    const v = ecart(s, j);
                    const texte = v.toLocaleString("fr-CA", { minimumFractionDigits: 1, maximumFractionDigits: 1, signDisplay: "exceptZero" });
                    return <td key={j}>{Math.abs(v) > 5 ? <strong>{texte}</strong> : texte}</td>;
                  })}
                  <td>{entier(s.demandes)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="note">
          +5 : le calcul prévoyait 5 fermetures de trop sur 100. Ce tableau juge le calcul, pas les arrondissements. Ceux qui ont moins de
          500 demandes n'y sont pas.
        </p>
        <details>
          <summary>Voir les {typesFaibles.length} types de demandes les moins bien prévus</summary>
          <div className="defile">
            <table>
              <thead><tr><th>Type de demande</th><th>Pire écart en points</th></tr></thead>
              <tbody>
                {typesFaibles.map((t) => (
                  <tr key={t.nom}><th scope="row">{t.nom}</th><td>{t.pire.toLocaleString("fr-CA", { maximumFractionDigits: 1, signDisplay: "always" })}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      </section>
      <section>
        <h2>Une idée refusée</h2>
        <p>
          Je pensais que la saison aiderait : la neige en hiver, les nids-de-poule au printemps. L'erreur a augmenté de{" "}
          {pourcent(-e.C_contre_B.gain)}. L'idée n'est donc pas utilisée.
        </p>
      </section>
      <p>Les règles ont été écrites avant le test. <a href="/guide/protocole/">Lire le protocole</a></p>
    </>
  );
}
