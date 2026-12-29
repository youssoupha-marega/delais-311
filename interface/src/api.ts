import { useEffect, useState } from "react";

export type Courbe = { courbe: number[]; bas: number | null; moitie: number | null; haut: number | null };
export type Choix = { types: { nom: string; cas: number }[]; arrondissements: string[]; jusqu_au: string };
export type Delai = Courbe & {
  type: string; arrondissement: string; cas_ville: number; cas_local: number; ecart_arrondissement: number | null; ecart_type: number | null; motifs: Record<string, number>;
};
export type Partie = Courbe & { id: number; type: string; arrondissement: string; mois: string; tranche: number };
type Point = { brier: number; prevu: number; reel: number };
export type Scores = {
  demandes: number; brier: number; fourchette: number; apres_3: Point; apres_10: Point; apres_30: Point; apres_90: Point;
};
export type Comparaison = {
  gain: number; bas: number; haut: number; arrondissements_gagnes: number; arrondissements: number; accepte: boolean;
};
export type Evaluation = {
  demandes: number; sans_assez_de_cas: number; methode: "A" | "B" | "C"; k: number; calibree: boolean;
  scores: Record<string, Scores>; B_contre_A: Comparaison; C_contre_B: Comparaison;
  par_mois: Record<string, Scores>; par_arrondissement: Record<string, Scores>; par_type: Record<string, Scores>;
};

export const DELAIS = [3, 10, 30, 90] as const;
export const TRANCHES = ["Moins de 3 jours", "De 3 à 10 jours", "De 10 à 30 jours", "De 30 à 90 jours", "Plus de 90 jours"];

export async function lire<T>(adresse: string): Promise<T> {
  const r = await fetch(adresse);
  const corps = await r.json();
  if (!r.ok) throw new Error(typeof corps.detail === "string" ? corps.detail : "Le serveur a refusé la demande.");
  return corps;
}

export function useApi<T>(adresse: string | null) {
  const [etat, setEtat] = useState<{ donnees?: T; erreur?: string }>({});
  useEffect(() => {
    if (!adresse) return;
    let actif = true;
    lire<T>(adresse)
      .then((donnees) => actif && setEtat({ donnees }))
      .catch((e: Error) => actif && setEtat({ erreur: e.message }));
    return () => { actif = false; };
  }, [adresse]);
  return etat;
}

export const entier = (v: number) => v.toLocaleString("fr-CA", { maximumFractionDigits: 0 });
export const pourcent = (v: number, chiffres = 0) =>
  v.toLocaleString("fr-CA", { style: "percent", maximumFractionDigits: chiffres });
export const dateLongue = (iso: string) =>
  new Date(`${iso}T12:00`).toLocaleDateString("fr-CA", { day: "numeric", month: "long", year: "numeric" });

/** Répartit 100 demandes dans les cinq tranches. Le total fait toujours 100. */
export function repartir(courbe: number[]): number[] {
  const cumul = [...DELAIS.map((j) => Math.round(courbe[j] * 100)), 100];
  return cumul.map((c, i) => c - (i ? cumul[i - 1] : 0));
}

/** Tranche la plus probable selon la courbe. */
export function favorite(courbe: number[]): number {
  const parts = [...DELAIS.map((j) => courbe[j]), 1].map((c, i, t) => c - (i ? t[i - 1] : 0));
  return parts.indexOf(Math.max(...parts));
}

const jours = (j: number) => (j <= 1 ? "1 jour" : `${j} jours`);

/** La réponse en une phrase, avant les points. */
export function reponse({ moitie }: Courbe): string {
  if (moitie === null) return "Moins de la moitié des demandes semblables sont fermées en 90 jours.";
  return `La moitié des demandes semblables sont fermées en ${jours(moitie)} ou moins.`;
}

/** Phrase de la fourchette de 10 à 90 %. */
export function fourchette({ bas, haut, courbe }: Courbe): string {
  if (bas === null) return "Moins de 10 demandes sur 100 sont fermées en 90 jours.";
  if (haut === null) return `10 sur 100 sont fermées en ${jours(bas)} ou moins. Après 90 jours, ${repartir(courbe)[4]} sur 100 sont encore ouvertes.`;
  if (haut <= 1) return "90 sur 100 sont fermées en 1 jour ou moins.";
  return `10 sur 100 sont fermées en ${jours(bas)} ou moins, et 90 sur 100 en ${jours(haut)} ou moins.`;
}
