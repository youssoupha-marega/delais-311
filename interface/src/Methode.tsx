const ETAPES = [
  ["Prendre deux ans de demandes", "Même type de demande, dans toute la ville et dans votre arrondissement."],
  ["Compter aussi les demandes ouvertes", "Les oublier donnerait des délais trop courts. On sait déjà qu'elles ont duré au moins jusqu'à aujourd'hui."],
  ["Mélanger l'arrondissement et la ville", "Avec beaucoup de cas, l'arrondissement compte le plus. Avec peu de cas, on suit la ville."],
  ["Vérifier sur des mois jamais vus", "On prévoit chaque mois avec le passé seulement, puis on compare avec la réalité."],
];

export function Methode() {
  return (
    <>
      <header className="entete">
        <h1>Comment c'est calculé ?</h1>
        <p>Pas de boîte noire : on compte des demandes semblables, sans oublier celles qui attendent encore.</p>
      </header>
      <ol className="etapes">{ETAPES.map(([t, d]) => <li key={t}><h2>{t}</h2><p>{d}</p></li>)}</ol>
      <section>
        <h2>Ce que ces chiffres ne disent pas</h2>
        <p>
          Ils ne disent pas si le problème est réglé, ni pourquoi un délai est long. Ils ne servent pas à comparer le travail des
          arrondissements : les demandes et les façons de les fermer ne sont pas les mêmes partout.
        </p>
      </section>
      <section>
        <h2>Pour aller plus loin</h2>
        <div className="liens">
          <a href="/guide/"><strong>La documentation</strong><span>Données, protocole, résultats et limites</span></a>
          <a href="/api/docs"><strong>L'API</strong><span>Obtenir un délai depuis votre propre code</span></a>
          <a href="https://github.com/youssoupha-marega/delais-311"><strong>Le code</strong><span>SQL, Python, FastAPI et React</span></a>
        </div>
      </section>
      <section>
        <h2>Source</h2>
        <p>
          <a href="https://donnees.montreal.ca/dataset/requete-311">Requêtes 311, Ville de Montréal</a>,{" "}
          <a href="https://creativecommons.org/licenses/by/4.0/deed.fr">CC BY 4.0</a>. Les demandes ont été regroupées et transformées en
          courbes. Aucune adresse n'est utilisée.
        </p>
      </section>
    </>
  );
}
