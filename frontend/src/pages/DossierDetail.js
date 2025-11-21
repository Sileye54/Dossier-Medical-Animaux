import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";

function DossierDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [dossier, setDossier] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function load() {
      setError(null);
      try {
        const res = await fetch(`http://127.0.0.1:8000/api/dossier/${id}/`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Erreur lors de la récupération du dossier");
        setDossier(data.dossier);
      } catch (err) {
        setError(String(err));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id]);

  if (loading) return <div className="container"><p>Chargement du dossier...</p></div>;

  if (error) return <div className="container"><p style={{ color: 'red' }}>{error}</p></div>;

  if (!dossier) return <div className="container"><p>Dossier introuvable.</p></div>;

  return (
    <div className="container">
      <h2>Dossier animal — {dossier.nom}</h2>
      <div style={{ marginBottom: 12 }}>
        <button className="btn" style={{ marginRight: 8 }} onClick={() => navigate(`/ajouter/${dossier.id}`)}>Ajouter une consultation</button>
        <button className="btn" onClick={() => navigate(`/modifier/${dossier.id}`)}>Mettre à jour le dossier</button>
      </div>

      <p><strong>Nom:</strong> {dossier.nom}</p>
      <p><strong>Espèce:</strong> {dossier.espece}</p>
      <p><strong>Age:</strong> {dossier.age || '-'}</p>
      <p><strong>Sexe:</strong> {dossier.sexe}</p>
      <p><strong>Nom du propriétaire:</strong> {dossier.proprietaire}</p>
      <p><strong>Numéro de téléphone:</strong> {dossier.numero_telephone || '-'}</p>
      <p><strong>Courriel:</strong> {dossier.courriel || '-'}</p>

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
  );
}

export default DossierDetail;
