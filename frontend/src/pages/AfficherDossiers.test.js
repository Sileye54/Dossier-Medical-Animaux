import React from "react";
import { render, screen } from "@testing-library/react";
import AfficherDossiers from "./AfficherDossiers";

jest.mock("../components/Header", () => () => <div data-testid="header" />);

const mockAuthFetch = jest.fn();
jest.mock("../context/AuthContext", () => ({
  useAuth: () => ({
    authFetch: mockAuthFetch,
    permissions: { canCreateDossier: true, canDeleteDossier: false },
  }),
}));

jest.mock("react-router-dom");

describe("AfficherDossiers (frontend)", () => {
  beforeEach(() => {
    mockAuthFetch.mockReset();
  });

  const renderWithRouter = (ui) => render(<>{ui}</>);

  test("affiche les dossiers chargés et le compteur", async () => {
    mockAuthFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        results: [
          {
            id: 1,
            nom: "Rex",
            dossier_id: "AN-1",
            espece: "Chien",
            age: 3,
            sexe: "MALE",
            proprietaire: "Dupont",
          },
        ],
      }),
    });
    renderWithRouter(<AfficherDossiers />);
    expect(await screen.findByText(/Rex/)).toBeInTheDocument();
    expect(screen.getByText(/dossier\(s\) trouvé\(s\) sur 1 total/i)).toBeInTheDocument();
  });

  test("affiche l'état vide avec bouton de création", async () => {
    mockAuthFetch.mockResolvedValueOnce({ ok: true, json: async () => ({ results: [] }) });
    renderWithRouter(<AfficherDossiers />);
    expect(await screen.findByText(/Aucun dossier trouvé/i)).toBeInTheDocument();
    expect(screen.getByText(/Créer le premier dossier/i)).toBeInTheDocument();
  });

  test("affiche une erreur quand le chargement échoue", async () => {
    mockAuthFetch.mockResolvedValueOnce({ ok: false, json: async () => ({ error: "oups" }) });
    renderWithRouter(<AfficherDossiers />);
    expect(await screen.findByText(/oups/i)).toBeInTheDocument();
  });

  test("affiche le bouton Nouveau dossier si autorisé", async () => {
    mockAuthFetch.mockResolvedValueOnce({ ok: true, json: async () => ({ results: [] }) });
    renderWithRouter(<AfficherDossiers />);
    expect(await screen.findByText(/Nouveau dossier/)).toBeInTheDocument();
  });

  test("affiche les infos du propriétaire", async () => {
    mockAuthFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        results: [
          {
            id: 2,
            nom: "Minou",
            dossier_id: "AN-2",
            espece: "Chat",
            age: 2,
            sexe: "FEMELLE",
            proprietaire: "Martin",
            numero_telephone: "123",
          },
        ],
      }),
    });
    renderWithRouter(<AfficherDossiers />);
    expect(await screen.findByText(/Minou/)).toBeInTheDocument();
    expect(screen.getByText(/Martin/)).toBeInTheDocument();
  });
});
