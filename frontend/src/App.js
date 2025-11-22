import React from "react";
import { Routes, Route } from "react-router-dom";
import Accueil from "./pages/Accueil";
import CreerDossier from "./pages/CreerDossier";
import ConsulterDossier from "./pages/ConsulterDossier";
import DossierDetail from "./pages/DossierDetail";
import AfficherDossiers from "./pages/AfficherDossiers";
import AjouterConsultation from "./pages/AjouterConsultation";
import ModifierDossier from "./pages/ModifierDossier";
import "./App.css";

function App() {
  return (
    <Routes>
      <Route path="/" element={<Accueil />} />
      <Route path="/creer" element={<CreerDossier />} />
      <Route path="/consulter" element={<ConsulterDossier />} />
          <Route path="/dossier/:id" element={<DossierDetail />} />
      <Route path="/afficher" element={<AfficherDossiers />} />
  <Route path="/ajouter/:id" element={<AjouterConsultation />} />
  <Route path="/modifier/:id" element={<ModifierDossier />} />
    </Routes>
  );
}

export default App;
