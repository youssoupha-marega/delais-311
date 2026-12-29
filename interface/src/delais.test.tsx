import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { favorite, fourchette, repartir, reponse } from "./api";
import { Deviner } from "./Deviner";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

/** Courbe en escalier : part fermée après 3, 10, 30 et 90 jours. */
const courbe = (a: number, b: number, c: number, d: number) =>
  Array.from({ length: 91 }, (_, j) => (j >= 90 ? d : j >= 30 ? c : j >= 10 ? b : j >= 3 ? a : 0));

test("les points font toujours 100", () => {
  expect(repartir(courbe(0.4, 0.65, 0.8, 0.92))).toEqual([40, 25, 15, 12, 8]);
  const serre = repartir(courbe(0.335, 0.335, 0.666, 0.999));
  expect(serre.reduce((a, b) => a + b)).toBe(100);
  expect(Math.min(...serre)).toBeGreaterThanOrEqual(0);
});

test("la tranche favorite est la plus probable", () => {
  expect(favorite(courbe(0.2, 0.7, 0.8, 0.9))).toBe(1);
});

test("la phrase dit quand des demandes restent ouvertes", () => {
  const c = { courbe: courbe(0.1, 0.2, 0.4, 0.58), moitie: 5 };
  expect(fourchette({ ...c, bas: 1, haut: 20 })).toBe("10 sur 100 sont fermées en 1 jour ou moins, et 90 sur 100 en 20 jours ou moins.");
  expect(fourchette({ ...c, bas: 4, haut: null })).toMatch("Après 90 jours, 42 sur 100 sont encore ouvertes.");
  expect(reponse({ ...c, bas: 1, haut: 9 })).toMatch("en 5 jours ou moins");
  expect(reponse({ ...c, moitie: null, bas: 1, haut: null })).toMatch("Moins de la moitié");
});

test("le jeu compte les points des deux joueurs, erreurs du calcul comprises", async () => {
  const partie = { id: 1, type: "Nid-de-poule", arrondissement: "Verdun", mois: "2026-01", tranche: 1, courbe: courbe(0.8, 0.9, 1, 1), bas: 3, moitie: 3, haut: 10 };
  vi.stubGlobal("fetch", async () => ({ ok: true, json: async () => partie }));
  render(<Deviner />);
  fireEvent.click(await screen.findByRole("button", { name: "De 3 à 10 jours" }));
  expect(screen.getByText("Elle a été fermée entre 3 et 10 jours.")).toBeTruthy();
  expect(screen.getByText(/il se trompe/)).toBeTruthy();
  expect(document.querySelector(".score")?.textContent).toBe("Vous : 1 sur 1. Le calcul : 0 sur 1.");
});
