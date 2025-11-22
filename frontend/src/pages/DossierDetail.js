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


            {dossier.consultations && dossier.consultations.length > 0 ? (
                <div style={{ display: "flex", flexDirection: "column", gap: "15px" }}>
                    {dossier.consultations.map((c) => (
                        <div
                            key={c.id}
                            style={{
                                padding: "12px",
                                borderRadius: "8px",
                            }}
                        ><strong>Consultations</strong>
                            <div style={{ marginBottom: 6 }}>
                                <strong>Date :</strong> {c.date}
                            </div>

                            {(c.motif || c.note) && (
                                <div style={{ marginBottom: 10 }}>
                                    <strong>Motif :</strong> {c.motif || c.note}
                                </div>
                            )}

                            {c.diagnostic && (
                                <div style={{ marginBottom: 10 }}>
                                    <strong>Diagnostic :</strong> {c.diagnostic}
                                </div>
                            )}

                            {c.prescriptions && c.prescriptions.length > 0 && (
                                <div>
                                    <strong>Prescriptions :</strong>

                                    <div style={{ marginTop: 6, paddingLeft: 10, display: "flex", flexDirection: "column", gap: "8px" }}>
                                        {c.prescriptions.map((p) => (
                                            <div
                                                key={p.id}
                                                style={{
                                                    padding: "8px",
                                                    borderRadius: "4px"
                                                }}
                                            >
                                                <div><strong>Médicament :</strong> {p.medicament}</div>

                                                {p.posologie && (
                                                    <div><strong>Posologie :</strong> {p.posologie}</div>
                                                )}

                                                {p.duree && (
                                                    <div><strong>Durée :</strong> {p.duree}</div>
                                                )}

                                                {p.notes && (
                                                    <div><strong>Notes :</strong> {p.notes}</div>
                                                )}
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            ) : (
                <p>Aucune consultation enregistrée.</p>
            )}


            <button className="btn" onClick={() => navigate('/')}>Accueil</button>

        </div>
    );
}

export default DossierDetail;
