import React, { useState } from "react";

function AjouterConsultation() {
  const [form, setForm] = useState({
    dossier_id: "",
    date: "",
    note: ""
  });

  const handleChange = (e) => {
    setForm({...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("http://127.0.0.1:8000/api/ajouter_consultation/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      });
      const data = await res.json();
      alert(data.message);
      setForm({ dossier_id: "", date: "", note: "" });
    } catch (err) {
      console.error(err);
      alert("Erreur lors de l'ajout de la consultation");
    }
  };

  return (
    <div className="container">
      <h2>Ajouter une consultation</h2>
      <form onSubmit={handleSubmit} className="form">
        <input name="dossier_id" type="number" placeholder="ID du dossier" value={form.dossier_id} onChange={handleChange} required />
        <input name="date" type="date" value={form.date} onChange={handleChange} required />
        <input name="note" placeholder="Note" value={form.note} onChange={handleChange} required />
        <button type="submit">Ajouter</button>
      </form>
    </div>
  );
}

export default AjouterConsultation;
