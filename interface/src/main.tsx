import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Accueil } from "./Accueil";
import { Deviner } from "./Deviner";
import { Methode } from "./Methode";
import { Preuves } from "./Preuves";
import "./style.css";

const PAGES = {
  "#/": ["Les délais", Accueil],
  "#/deviner": ["Deviner", Deviner],
  "#/preuves": ["Les preuves", Preuves],
  "#/methode": ["Méthode", Methode],
} as const;

function Application() {
  const [adresse, setAdresse] = useState(window.location.hash);
  useEffect(() => {
    const changer = () => {
      setAdresse(window.location.hash);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", changer);
    return () => window.removeEventListener("hashchange", changer);
  }, []);
  const active = adresse in PAGES ? (adresse as keyof typeof PAGES) : "#/";
  const Page = PAGES[active][1];
  return (
    <>
      <nav>
        <a className="marque" href="#/">
          <svg viewBox="0 0 32 32" aria-hidden="true">{[6, 16, 26].flatMap((y) => [6, 16, 26].map((x) => <circle key={`${x}${y}`} cx={x} cy={y} r="3.6" className={x + y > 40 ? "vide" : undefined} />))}</svg>
          Délais du 311
        </a>
        <div>
          {Object.entries(PAGES).map(([lien, [nom]]) => (
            <a key={lien} href={lien} aria-current={lien === active ? "page" : undefined}>{nom}</a>
          ))}
        </div>
      </nav>
      <main><Page /></main>
      <footer>
        <p><strong>Projet indépendant, sans lien avec la Ville de Montréal.</strong></p>
        <p>
          Pour suivre votre demande, appelez le 311. Données : Ville de Montréal (CC BY 4.0). Réalisé par{" "}
          <a href="https://www.youssouphamarega.com">Youssoupha Marega</a>.
        </p>
      </footer>
    </>
  );
}

createRoot(document.getElementById("racine")!).render(<StrictMode><Application /></StrictMode>);
