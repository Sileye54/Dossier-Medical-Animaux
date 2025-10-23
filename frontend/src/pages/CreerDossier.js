import React, { useState } from "react";

function CreerDossier() {
  const [form, setForm] = useState({
    nom: "",
    prenom: "",
    age: "",
    maladie: ""
  });

  const handleChange = (e) => {
    setForm({...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("http://127.0.0.1:8000/api/creer_dossier/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      });
      const data = await res.json();
      alert(data.message);
      setForm({ nom: "", prenom: "", age: "", maladie: "" });
    } catch (err) {
      console.error(err);
      alert("Erreur lors de la création du dossier");
    }
  };

  return (
    <div className="container">
      <h2>Créer un dossier médical</h2>
      <form onSubmit={handleSubmit} className="form">
        <input name="nom" placeholder="Nom" value={form.nom} onChange={handleChange} required />
        <input name="prenom" placeholder="Prénom" value={form.prenom} onChange={handleChange} required />
        <input name="age" type="number" placeholder="Âge" value={form.age} onChange={handleChange} required />
        <input name="maladie" placeholder="Maladie" value={form.maladie} onChange={handleChange} required />
        <button type="submit">Créer</button>
      </form>
    </div>
  );
}

export default CreerDossier;
