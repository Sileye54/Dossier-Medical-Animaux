import React, { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";

function AjouterConsultation() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [form, setForm] = useState({ date: "", motif: "", diagnostic: "" });
  const [error, setError] = useState(null);
  const [showPrescription, setShowPrescription] = useState(false);
  const [prescription, setPrescription] = useState({ medicament: "", posologie: "", duree: "", notes: "" });

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      // include prescription if the user filled it and requested to add
      const payload = { ...form };
      if (showPrescription && prescription.medicament) {
        payload.prescriptions = [prescription];
      }

      const res = await fetch(`http://127.0.0.1:8000/api/dossier/${id}/consultation/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Erreur lors de la création");
      // navigate to dossier detail so user sees the consultation + prescription
      navigate(`/dossier/${id}`);
    } catch (err) {
      setError(String(err));
    }
  };

  const togglePrescription = () => setShowPrescription((s) => !s);

  const handlePrescriptionChange = (e) => setPrescription((p) => ({ ...p, [e.target.name]: e.target.value }));

  return (
    <div className="container">
      <h2>Ajouter une consultation</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}
      <form onSubmit={handleSubmit} className="form">
        <input type="date" name="date" value={form.date} onChange={handleChange} />
        <input name="motif" placeholder="Motif" value={form.motif} onChange={handleChange} />
        <textarea name="diagnostic" placeholder="Diagnostic" value={form.diagnostic} onChange={handleChange} />
        {showPrescription && (
          <div style={{ marginTop: 12, width: '100%' }}>
            <h4>Prescription</h4>
            <input name="medicament" placeholder="Médicament" value={prescription.medicament} onChange={handlePrescriptionChange} />
            <input name="posologie" placeholder="Posologie" value={prescription.posologie} onChange={handlePrescriptionChange} />
            <input name="duree" placeholder="Durée" value={prescription.duree} onChange={handlePrescriptionChange} />
            <textarea name="notes" placeholder="Notes" value={prescription.notes} onChange={handlePrescriptionChange} />
          </div>
        )}
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <button type="button" className="btn" onClick={togglePrescription} style={{ background: 'linear-gradient(135deg,#4caf50 0%, #2e7d32 100%)' }}>
            {showPrescription ? 'Annuler prescription' : 'Ajouter prescription'}
          </button>
          <button type="submit">Ajouter</button>
        </div>

        
      </form>
    </div>
  );
}

export default AjouterConsultation;
