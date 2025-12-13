import React from "react";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import ConsulterDossier from "./ConsulterDossier";

jest.mock("../components/Header", () => () => <div data-testid="header" />);

const mockAuthFetch = jest.fn();
jest.mock("../context/AuthContext", () => ({
  useAuth: () => ({ authFetch: mockAuthFetch }),
}));

jest.mock("react-router-dom");

describe("ConsulterDossier (frontend)", () => {
  beforeEach(() => {
    mockAuthFetch.mockReset();
  });

  const renderWithRouter = (ui) => render(<>{ui}</>);

  test("affiche le champ de recherche et le bouton filtres", () => {
    renderWithRouter(<ConsulterDossier />);
    expect(screen.getByPlaceholderText(/ID, nom de l'animal/i)).toBeInTheDocument();
    expect(screen.getByText(/Filtres/i)).toBeInTheDocument();
  });

  test("affiche un message d’erreur quand la recherche est vide", async () => {
    renderWithRouter(<ConsulterDossier />);
    fireEvent.click(screen.getByRole("button", { name: /Rechercher/i }));
    expect(
      await screen.findByText(/Veuillez saisir un terme de recherche/i)
    ).toBeInTheDocument();
  });

  test("affiche un résultat et les filtres", async () => {
    mockAuthFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        results: [
          { id: 1, nom: "Rex", dossier_id: "AN-1", espece: "Chien", proprietaire: "Dupont" },
          { id: 2, nom: "Minou", dossier_id: "AN-2", espece: "Chat", proprietaire: "Martin" },
        ],
      }),
    });

    renderWithRouter(<ConsulterDossier />);
    fireEvent.change(screen.getByPlaceholderText(/ID, nom de l'animal/i), {
      target: { value: "re" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Rechercher/i }));

    expect(await screen.findByText(/Rex/)).toBeInTheDocument();
    expect(screen.getByText(/Filtres/)).toBeInTheDocument();

    fireEvent.click(screen.getByText(/Filtres/));
    const selects = screen.getAllByRole("combobox");
    fireEvent.change(selects[0], { target: { value: "Chien" } });

    await waitFor(() => {
      expect(screen.getByText(/Rex/)).toBeInTheDocument();
      expect(screen.queryByText(/Minou/)).not.toBeInTheDocument();
    });
  });
});
