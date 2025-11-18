import React, { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";

function AjouterConsultation() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [form, setForm] = useState({ date: "", motif: "", diagnostic: "" });
  const [error, setError] = useState(null);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/dossier/${id}/consultation/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Erreur lors de la création");
      // back to consult page (user can see new consultation)
      navigate(`/consulter`);
    } catch (err) {
      setError(String(err));
    }
  };

  return (
    <div className="container">
      <h2>Ajouter une consultation</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}
      <form onSubmit={handleSubmit} className="form">
        <input type="date" name="date" value={form.date} onChange={handleChange} />
        <input name="motif" placeholder="Motif" value={form.motif} onChange={handleChange} />
        <textarea name="diagnostic" placeholder="Diagnostic" value={form.diagnostic} onChange={handleChange} />
        <button type="submit">Ajouter</button>
      </form>
    </div>
  );
}

export default AjouterConsultation;
