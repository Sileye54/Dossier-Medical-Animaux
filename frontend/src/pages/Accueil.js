import React from "react";
import { useNavigate } from "react-router-dom";

function Accueil() {
  const navigate = useNavigate();

  const cards = [
    { title: "Créer un dossier médical", path: "/creer" },
    { title: "Consulter un dossier médical", path: "/consulter" },
    { title: "Afficher tous les dossiers médicaux", path: "/afficher" },
    { title: "Ajouter une consultation", path: "/ajouter" },
  ];

  return (
    <div className="container">
      <h1>Gestion des Dossiers Médicaux</h1>
      <div className="cards">
        {cards.map((card) => (
          <div
            key={card.path}
            className="card"
            onClick={() => navigate(card.path)}
          >
            {card.title}
          </div>
        ))}
      </div>
    </div>
  );
}

export default Accueil;
