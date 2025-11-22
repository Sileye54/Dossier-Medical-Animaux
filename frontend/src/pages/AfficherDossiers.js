import React from "react";
import { useNavigate } from "react-router-dom";

function AfficherDossiers() {
  const navigate = useNavigate();
  return (
    <div className="container">
      <h2>Afficher tous les dossiers médicaux</h2>
      <div style={{ marginBottom: 10 }}>
        <button className="btn" onClick={() => navigate('/')}>Accueil</button>
      </div>
      <p>En cours de veloppement</p>
    </div>
  );
}

export default AfficherDossiers;
