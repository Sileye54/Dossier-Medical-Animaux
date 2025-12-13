import React from "react";
import { render, screen, fireEvent, waitFor, act } from "@testing-library/react";
import AdminUtilisateurs from "./AdminUtilisateurs";

jest.mock("../components/Header", () => () => <div data-testid="header" />);

const mockAuthFetch = jest.fn();

jest.mock("../context/AuthContext", () => ({
  useAuth: () => ({ authFetch: mockAuthFetch }),
}));

const flushPromises = () => new Promise(setImmediate);

describe("AdminUtilisateurs", () => {
  beforeEach(() => {
    mockAuthFetch.mockReset();
  });

  test("affiche la liste des utilisateurs chargés", async () => {
    mockAuthFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        results: [{ id: 1, username: "vet", email: "vet@x.fr", roles: ["VETO"] }],
      }),
    });

    await act(async () => render(<AdminUtilisateurs />));
    expect(await screen.findByText(/vet@x.fr/)).toBeInTheDocument();
    expect(screen.getAllByText("Vétérinaire").length).toBeGreaterThan(0);
  });

  test("affiche un message si aucun compte", async () => {
    mockAuthFetch.mockResolvedValueOnce({ ok: true, json: async () => ({ results: [] }) });

    render(<AdminUtilisateurs />);
    expect(await screen.findByText(/Aucun compte pour le moment/i)).toBeInTheDocument();
  });

  test("affiche une erreur si le chargement échoue", async () => {
    mockAuthFetch.mockResolvedValueOnce({ ok: false, json: async () => ({ detail: "boom" }) });

    render(<AdminUtilisateurs />);
    expect(await screen.findByText(/boom/)).toBeInTheDocument();
  });

  test("valide les champs requis avant création", async () => {
    mockAuthFetch.mockResolvedValueOnce({ ok: true, json: async () => ({ results: [] }) });

    await act(async () => render(<AdminUtilisateurs />));
    fireEvent.click(screen.getByRole("button", { name: /Ajouter/i }));
    expect(await screen.findByText(/Nom et email sont requis/i)).toBeInTheDocument();
  });

  test("modifie le rôle sélectionné dans le formulaire", async () => {
    mockAuthFetch.mockResolvedValueOnce({ ok: true, json: async () => ({ results: [] }) });

    render(<AdminUtilisateurs />);
    const select = screen.getAllByRole("combobox")[0];
    fireEvent.change(select, { target: { value: "ASSISTANT" } });
    expect(select.value).toBe("ASSISTANT");
  });
});
