import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

function ConsulterDossier() {
  const [query, setQuery] = useState("");
  const [dossier, setDossier] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setDossier(null);
    setResults(null);
    if (!query) return setError("Veuillez saisir un terme de recherche (id, nom de l'animal ou nom du propriétaire).");
    setLoading(true);
    try {
      // First try the search endpoint which can return multiple matches
      const res = await fetch(`http://127.0.0.1:8000/api/dossier/search/?q=${encodeURIComponent(query)}`);
      const data = await res.json();
      if (!res.ok) {
        setError(data.error || "Erreur lors de la recherche");
      } else {
        if (data.results && data.results.length === 1) {
          // Single match — fetch full dossier details
          const single = data.results[0];
          // redirect to dedicated dossier page
          navigate(`/dossier/${single.dossier_id || single.id}`);
        } else {
          setResults(data.results || []);
        }
      }
    } catch (err) {
      console.error(err);
      setError("Erreur réseau");
    } finally {
      setLoading(false);
    }
  };

  const loadFull = (item) => {
    // navigate to the dedicated dossier page
    navigate(`/dossier/${item.dossier_id || item.id}`);
  };

  return (
    <div className="container">
      <h2>Consulter un dossier</h2>
      <form onSubmit={handleSubmit} className="form">
        <input
          name="query"
          placeholder="Rechercher par ID, nom de l'animal ou nom du propriétaire"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button type="submit">Rechercher</button>
      </form>

      {loading && <p>Chargement...</p>}
      {error && <p style={{ color: "red" }}>{error}</p>}

      {results && results.length > 0 && (
        <div>
          <h4>Résultats ({results.length})</h4>
          <ul>
            {results.map((r) => (
              <li key={r.id} style={{ marginBottom: 6 }}>
                <strong>{r.nom}</strong> — {r.espece} — propriétaire: {r.proprietaire} {r.dossier_id ? ` (ID: ${r.dossier_id})` : ''}
                <button className="btn" style={{ marginLeft: 8 }} onClick={() => loadFull(r)}>Voir</button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {dossier && (
        <div className="dossier">
          <h3>Dossier #{dossier.id}</h3>
          <div style={{ marginBottom: 10 }}>
            <button className="btn" onClick={() => navigate(`/ajouter/${dossier.id}`)} style={{ marginRight: 8 }}>Ajouter une consultation</button>
            <button className="btn" onClick={() => navigate(`/modifier/${dossier.id}`)}>Mettre à jour le dossier</button>
          </div>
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
                <li key={c.id} style={{ marginBottom: 8 }}>
                  <div><strong>{c.date}</strong>: {c.note}</div>
                  {c.prescriptions && c.prescriptions.length > 0 && (
                    <div style={{ marginLeft: 12, marginTop: 6 }}>
                      <strong>Prescriptions:</strong>
                      <ul>
                        {c.prescriptions.map((p) => (
                          <li key={p.id}>{p.medicament} {p.posologie ? `— ${p.posologie}` : ''} {p.duree ? `(${p.duree})` : ''}{p.notes ? ` — ${p.notes}` : ''}</li>
                        ))}
                      </ul>
                    </div>
                  )}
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
