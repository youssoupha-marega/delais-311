import { repartir, TRANCHES } from "./api";

/** 100 points, un par demande, colorés selon la tranche où elle est fermée. */
export function Points({ courbe, marque }: { courbe: number[]; marque?: number }) {
  const parts = repartir(courbe);
  const points = parts.flatMap((n, i) => Array<number>(n).fill(i));
  return (
    <div className="points">
      <svg viewBox="0 0 200 200" role="img" aria-label={parts.map((n, i) => `${TRANCHES[i]} : ${n}`).join(", ")}>
        {points.map((t, i) => <circle key={i} cx={10 + (i % 10) * 20} cy={10 + Math.floor(i / 10) * 20} r={7.5} className={`t${t}`} />)}
      </svg>
      <ul className="legende">
        {parts.map((n, i) => (
          <li key={i} className={marque === i ? "marque-ici" : undefined}>
            <svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="7.5" className={`t${i}`} /></svg>
            <span>{TRANCHES[i]}</span><b>{n}</b>
          </li>
        ))}
      </ul>
    </div>
  );
}
