import React, { useState } from "react";

function ConsulterDossier() {
  const [dossierId, setDossierId] = useState("");
  const [dossier, setDossier] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setDossier(null);
    if (!dossierId) return setError("Veuillez saisir un ID de dossier.");
    setLoading(true);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/dossier/${dossierId}/`);
      const data = await res.json();
      if (res.ok) {
        setDossier(data.dossier);
      } else {
        setError(data.error || "Erreur lors de la récupération du dossier");
      }
    } catch (err) {
      console.error(err);
      setError("Erreur réseau");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <h2>Consulter un dossier</h2>
      <form onSubmit={handleSubmit} className="form">
        <input
          name="dossierId"
          placeholder="ID du dossier"
          value={dossierId}
          onChange={(e) => setDossierId(e.target.value)}
          required
        />
        <button type="submit">Rechercher</button>
      </form>

      {loading && <p>Chargement...</p>}
      {error && <p style={{ color: "red" }}>{error}</p>}

      {dossier && (
        <div className="dossier">
          <h3>Dossier #{dossier.id}</h3>
          <p><strong>Nom:</strong> {dossier.nom}</p>
          <p><strong>Espèce:</strong> {dossier.espece}</p>
          <p><strong>Age:</strong> {dossier.age || "-"}</p>
          <p><strong>Sexe:</strong> {dossier.sexe}</p>
          <p><strong>Nom du propriétaire:</strong> {dossier.proprietaire}</p>
          <p><strong>Numéro de téléphone:</strong> {dossier.numero_telephone || "-"}</p>
          <p><strong>Courriel:</strong> {dossier.courriel || "-"}</p>
          

          <h4>Consultations</h4>
          {dossier.consultations && dossier.consultations.length > 0 ? (
            <ul>
              {dossier.consultations.map((c) => (
                <li key={c.id}>
                  <strong>{c.date}</strong>: {c.note}
                </li>
              ))}
            </ul>
          ) : (
            <p>Aucune consultation enregistrée.</p>
          )}
        </div>
      )}
    </div>
  );
}

export default ConsulterDossier;
