import { useState } from "react";
import { favorite, TRANCHES, useApi, type Partie } from "./api";
import { Points } from "./Points";

const SUITES = ["en moins de 3 jours", "entre 3 et 10 jours", "entre 10 et 30 jours", "entre 30 et 90 jours"];
const suite = (t: number) => (t < 4 ? `Elle a été fermée ${SUITES[t]}.` : "Après 90 jours, elle était encore ouverte.");
const moisLong = (m: string) => new Date(`${m}-15T12:00`).toLocaleDateString("fr-CA", { month: "long", year: "numeric" });

type Score = { vous: number; calcul: number; tours: number };

/** Une manche : la demande est tirée au montage du composant. */
function Manche({ tour, score, compter, suivante }: {
  tour: number; score: Score; compter: (vous: boolean, calcul: boolean) => void; suivante: () => void;
}) {
  const [choix, setChoix] = useState<number | null>(null);
  const { donnees: p, erreur } = useApi<Partie>(`/api/deviner?tour=${tour}`);
  if (erreur) return <p className="avis">Les demandes ne répondent pas. Rechargez la page dans un instant.</p>;
  if (!p) return <p className="avis">Tirage d'une demande…</p>;
  const vraie = p.tranche;
  const calcul = favorite(p.courbe);
  const jouer = (i: number) => { setChoix(i); compter(i === vraie, calcul === vraie); };
  return (
    <>
      <div className="carte-demande">
        <h2>{p.type}</h2>
        <p>{p.arrondissement}, déposée en {moisLong(p.mois)}</p>
        <div className="reponses">
          {TRANCHES.map((t, i) => (
            <button key={t} disabled={choix !== null} aria-pressed={choix === i} onClick={() => jouer(i)}
              className={choix !== null && i === vraie ? "juste" : undefined}>
              {t}{choix !== null && i === vraie ? " ✓" : ""}
            </button>
          ))}
        </div>
      </div>
      {choix !== null && (
        <div className="reponse" aria-live="polite">
          <h2>{suite(p.tranche)}</h2>
          <p>
            {choix === vraie ? "Bien vu." : "Raté."} Le calcul misait sur « {TRANCHES[calcul].toLowerCase()} » :{" "}
            {calcul === vraie ? "il a raison." : "il se trompe."}
          </p>
          <Points courbe={p.courbe} marque={vraie} />
          <p className="score">Vous : <b>{score.vous}</b> sur {score.tours}. Le calcul : <b>{score.calcul}</b> sur {score.tours}.</p>
          <button className="suite" onClick={suivante}>Une autre demande</button>
        </div>
      )}
    </>
  );
}

export function Deviner() {
  const [tour, setTour] = useState(0);
  const [score, setScore] = useState<Score>({ vous: 0, calcul: 0, tours: 0 });
  return (
    <>
      <header className="entete">
        <h1>Fermée en combien de temps ?</h1>
        <p>Voici une vraie demande, tirée au hasard. Le calcul ne connaissait que les mois d'avant.</p>
      </header>
      <Manche
        key={tour} tour={tour} score={score} suivante={() => setTour(tour + 1)}
        compter={(v, c) => setScore((s) => ({ vous: s.vous + +v, calcul: s.calcul + +c, tours: s.tours + 1 }))}
      />
    </>
  );
}
