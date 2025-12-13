import React from "react";
import { Routes, Route } from "react-router-dom";
import Accueil from "./pages/Accueil";
import CreerDossier from "./pages/CreerDossier";
import ConsulterDossier from "./pages/ConsulterDossier";
import DossierDetail from "./pages/DossierDetail";
import AfficherDossiers from "./pages/AfficherDossiers";
import AjouterConsultation from "./pages/AjouterConsultation";
import ModifierDossier from "./pages/ModifierDossier";
import Login from "./pages/Login";
import AdminUtilisateurs from "./pages/AdminUtilisateurs";
import ChangerMotDePasse from "./pages/ChangerMotDePasse";
import ProtectedRoute from "./components/ProtectedRoute";
import "./App.css";

function App() {
  return (
    <Routes>
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Accueil />
          </ProtectedRoute>
        }
      />
      <Route
        path="/creer"
        element={
          <ProtectedRoute>
            <CreerDossier />
          </ProtectedRoute>
        }
      />
      <Route
        path="/consulter"
        element={
          <ProtectedRoute>
            <ConsulterDossier />
          </ProtectedRoute>
        }
      />
      <Route
        path="/dossier/:id"
        element={
          <ProtectedRoute>
            <DossierDetail />
          </ProtectedRoute>
        }
      />
      <Route
        path="/afficher"
        element={
          <ProtectedRoute>
            <AfficherDossiers />
          </ProtectedRoute>
        }
      />
      <Route
        path="/ajouter/:id"
        element={
          <ProtectedRoute rolesAllowed={["ADMIN", "VETO"]}>
            <AjouterConsultation />
          </ProtectedRoute>
        }
      />
      <Route
        path="/modifier/:id"
        element={
          <ProtectedRoute>
            <ModifierDossier />
          </ProtectedRoute>
        }
      />
      <Route path="/login" element={<Login />} />
      <Route
        path="/changer-mot-de-passe"
        element={
          <ProtectedRoute>
            <ChangerMotDePasse />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin-utilisateurs"
        element={
          <ProtectedRoute rolesAllowed={["ADMIN"]}>
            <AdminUtilisateurs />
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}

export default App;
